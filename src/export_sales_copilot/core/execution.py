"""Fail-closed execution boundary with mock-only adapters."""

from __future__ import annotations

from typing import List, Optional, Protocol

from ..models import Action, ActionPlan, ActionResult, ApprovalManifest, WorkflowState, utc_now
from .approval import ApprovalAuthority
from .audit import AuditLog
from .errors import (
    ApprovalRequiredError,
    DuplicateActionError,
    RiskBlockedError,
    StateConflictError,
    UnsafeAdapterError,
)
from .idempotency import InMemoryIdempotencyStore
from .state import MemoryWorkflowStateStore
from .suppression import SuppressionList


class ActionAdapter(Protocol):
    name: str
    external_side_effects: bool

    def execute(self, action: Action) -> ActionResult:
        ...


class MockActionAdapter:
    """Record what would happen without any network or external side effect."""

    name = "mock"
    external_side_effects = False

    def __init__(self) -> None:
        self.calls: List[str] = []

    def execute(self, action: Action) -> ActionResult:
        self.calls.append(action.action_id)
        return ActionResult(
            action_id=action.action_id,
            status="mocked",
            adapter=self.name,
            detail={
                "effect": "not externally delivered",
                "kind": action.kind,
                "idempotency_key": action.idempotency_key,
            },
        )


class ActionExecutor:
    def __init__(
        self,
        authority: Optional[ApprovalAuthority] = None,
        adapter: Optional[ActionAdapter] = None,
        suppression: Optional[SuppressionList] = None,
        idempotency: Optional[InMemoryIdempotencyStore] = None,
        state_store=None,
        audit: Optional[AuditLog] = None,
    ) -> None:
        self.authority = authority or ApprovalAuthority()
        self.adapter = adapter or MockActionAdapter()
        self.suppression = suppression or SuppressionList()
        self.idempotency = idempotency or InMemoryIdempotencyStore()
        self.state_store = state_store or MemoryWorkflowStateStore()
        self.audit = audit or AuditLog()

    def _audit_block(self, plan: ActionPlan, decision: str, reason: str) -> None:
        self.audit.append(
            "execution_decision",
            plan.plan_id,
            decision,
            {"plan_hash": plan.plan_hash, "reason": reason},
        )

    def execute(
        self,
        plan: ActionPlan,
        manifest: Optional[ApprovalManifest],
        state: Optional[WorkflowState] = None,
    ) -> WorkflowState:
        if manifest is None:
            self._audit_block(plan, "blocked_no_approval", "approval manifest is required")
            raise ApprovalRequiredError("execution requires an approval manifest")
        try:
            self.authority.validate(plan, manifest)
        except Exception as exc:
            self._audit_block(plan, "blocked_invalid_approval", str(exc))
            raise
        if not plan.risk.allowed:
            self._audit_block(plan, "blocked_risk", "; ".join(plan.risk.reasons))
            raise RiskBlockedError("plan risk assessment does not allow execution")
        # This public reference implementation intentionally has no live-action
        # mode.  Merely supplying an object with execute() is insufficient: its
        # capability declaration must explicitly prove it is side-effect-free.
        if getattr(self.adapter, "external_side_effects", None) is not False:
            self._audit_block(
                plan,
                "blocked_unsafe_adapter",
                "adapter does not explicitly declare external_side_effects=False",
            )
            raise UnsafeAdapterError("only explicitly side-effect-free adapters are permitted")

        action_ids = [action.action_id for action in plan.actions]
        idempotency_keys = [action.idempotency_key for action in plan.actions]
        if len(set(action_ids)) != len(action_ids) or len(set(idempotency_keys)) != len(idempotency_keys):
            self._audit_block(plan, "blocked_duplicate", "duplicate action id or idempotency key")
            raise DuplicateActionError("plan contains duplicate action ids or idempotency keys")

        # Re-check suppression immediately before any adapter call so an opt-out
        # received after approval invalidates the whole batch atomically.
        try:
            for action in plan.actions:
                self.suppression.assert_action_allowed(action)
        except Exception as exc:
            self._audit_block(plan, "blocked_suppressed", str(exc))
            raise

        current = state or self.state_store.load(plan.plan_id)
        if current is None:
            current = WorkflowState(workflow_id=plan.plan_id, plan_hash=plan.plan_hash)
        if current.workflow_id != plan.plan_id:
            raise StateConflictError("workflow state belongs to a different workflow")
        if current.plan_hash and current.plan_hash != plan.plan_hash:
            raise StateConflictError("workflow state belongs to a different plan hash")
        if not current.plan_hash:
            current.plan_hash = plan.plan_hash
        if not set(current.completed_action_ids).issubset(set(action_ids)):
            raise StateConflictError("workflow state references actions outside the plan")
        for completed_id in current.completed_action_ids:
            if completed_id not in current.results:
                raise StateConflictError("completed workflow action is missing its result")

        current.attempts += 1
        current.stage = "executing"
        current.updated_at = utc_now()
        self.state_store.save(current)

        for action in plan.actions:
            if action.action_id in current.completed_action_ids:
                continue
            cached = self.idempotency.get(action.idempotency_key)
            try:
                result = cached if cached is not None else self.adapter.execute(action)
                if result.action_id != action.action_id:
                    raise StateConflictError("adapter returned a result for the wrong action")
                if cached is None:
                    self.idempotency.complete(action.idempotency_key, result)
            except Exception as exc:
                current.stage = "partial"
                current.updated_at = utc_now()
                self.state_store.save(current)
                self.audit.append(
                    "action_result",
                    plan.plan_id,
                    "failed",
                    {"action_id": action.action_id, "error_type": type(exc).__name__},
                )
                raise
            current.results[action.action_id] = result
            current.completed_action_ids.append(action.action_id)
            current.updated_at = utc_now()
            self.state_store.save(current)
            self.audit.append(
                "action_result",
                plan.plan_id,
                "deduplicated" if cached is not None else "mock_executed",
                {"action_id": action.action_id, "adapter": result.adapter, "status": result.status},
            )

        current.stage = "completed"
        current.updated_at = utc_now()
        self.state_store.save(current)
        self.audit.append(
            "execution_decision",
            plan.plan_id,
            "completed_mock_only",
            {
                "plan_hash": plan.plan_hash,
                "manifest_id": manifest.manifest_id,
                "completed_actions": len(current.completed_action_ids),
            },
        )
        return current
