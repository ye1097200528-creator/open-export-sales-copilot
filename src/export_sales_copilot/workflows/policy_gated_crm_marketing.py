"""Automatic, policy-gated, mock-only synthetic CRM queue workflow."""

from __future__ import annotations

import hmac
from dataclasses import dataclass
from datetime import date
from typing import Any, Dict, Iterable, List, Optional, Tuple

from ..core.approval import ApprovalAuthority
from ..core.audit import AuditLog
from ..core.errors import PlanAlteredError, RiskBlockedError
from ..core.execution import ActionExecutor, MockActionAdapter
from ..core.idempotency import InMemoryIdempotencyStore
from ..core.state import MemoryWorkflowStateStore
from ..core.suppression import SuppressionList, normalize_identifier
from ..models import (
    Action,
    ActionPlan,
    ApprovalManifest,
    MessageDraft,
    Qualification,
    RiskAssessment,
    WorkflowState,
    stable_hash,
)


def _require_day(value: str) -> str:
    try:
        return date.fromisoformat(value).isoformat()
    except (TypeError, ValueError) as exc:
        raise ValueError("day must be an ISO date in YYYY-MM-DD form") from exc


def _valid_recipient(value: str) -> bool:
    local, separator, domain = value.strip().partition("@")
    return bool(separator and local and "." in domain and not domain.startswith("."))


@dataclass(frozen=True)
class CRMMarketingRecord:
    """Minimal synthetic record supplied to the local policy gate."""

    record_id: str
    company: str
    recipient: str
    followup_context: str
    consent: bool = False
    evidence_complete: bool = True
    policy_risk: bool = False
    opted_out: bool = False
    language: str = "en"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "record_id": self.record_id,
            "company": self.company,
            "recipient": self.recipient,
            "followup_context": self.followup_context,
            "consent": self.consent,
            "evidence_complete": self.evidence_complete,
            "policy_risk": self.policy_risk,
            "opted_out": self.opted_out,
            "language": self.language,
        }


@dataclass(frozen=True)
class CRMQueueDecision:
    record_id: str
    status: str
    reasons: Tuple[str, ...]
    action_id: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "record_id": self.record_id,
            "status": self.status,
            "reasons": list(self.reasons),
            "action_id": self.action_id,
        }


@dataclass(frozen=True)
class CRMFollowupQueueEntry:
    action_id: str
    record_id: str
    company: str
    recipient: str
    subject: str
    body: str
    language: str
    idempotency_key: str

    def to_dict(self) -> Dict[str, str]:
        return {
            "action_id": self.action_id,
            "record_id": self.record_id,
            "company": self.company,
            "recipient": self.recipient,
            "subject": self.subject,
            "body": self.body,
            "language": self.language,
            "idempotency_key": self.idempotency_key,
        }

    def to_action(self) -> Action:
        return Action(
            action_id=self.action_id,
            kind="crm_followup_preview",
            target=self.recipient,
            payload={
                "record_id": self.record_id,
                "company": self.company,
                "subject": self.subject,
                "body": self.body,
                "language": self.language,
                "delivery": "mock_only",
            },
            idempotency_key=self.idempotency_key,
            requires_approval=True,
        )


@dataclass(frozen=True)
class CRMMarketingPrepared:
    day: str
    queue_hash: str
    entries: Tuple[CRMFollowupQueueEntry, ...]
    decisions: Tuple[CRMQueueDecision, ...]
    plan: ActionPlan

    @property
    def action_ids(self) -> Tuple[str, ...]:
        return tuple(item.action_id for item in self.entries)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "day": self.day,
            "queue_hash": self.queue_hash,
            "entries": [item.to_dict() for item in self.entries],
            "decisions": [item.to_dict() for item in self.decisions],
            "action_ids": list(self.action_ids),
            "plan": self.plan.to_dict(),
            "plan_hash": self.plan.plan_hash,
        }


@dataclass(frozen=True)
class CRMPolicyAuthorization:
    """Public summary of a local mechanical policy decision.

    ``authorization_hash`` is an accidental-change checksum, not a signature or
    identity proof.  The private manifest field only bridges to the existing
    fail-closed executor and is omitted from ``to_dict``.
    """

    authorization_id: str
    queue_hash: str
    authorized_action_ids: Tuple[str, ...]
    authorization_hash: str
    _manifest: ApprovalManifest

    def to_dict(self) -> Dict[str, Any]:
        return {
            "authorization_id": self.authorization_id,
            "decision": "policy_authorized",
            "queue_hash": self.queue_hash,
            "authorized_action_ids": list(self.authorized_action_ids),
            "authorization_hash": self.authorization_hash,
        }


@dataclass(frozen=True)
class CRMMarketingRun:
    status: str
    prepared: CRMMarketingPrepared
    authorization: Optional[CRMPolicyAuthorization]
    state: Optional[WorkflowState]
    audit_records: Tuple[Dict[str, Any], ...]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "status": self.status,
            "prepared": self.prepared.to_dict(),
            "authorization": self.authorization.to_dict() if self.authorization else None,
            "state": self.state.to_dict() if self.state else None,
            "audit": list(self.audit_records),
            "external_delivery": False,
        }


def _queue_hash(
    day: str,
    entries: Tuple[CRMFollowupQueueEntry, ...],
    decisions: Tuple[CRMQueueDecision, ...],
) -> str:
    return stable_hash(
        {
            "version": 1,
            "day": day,
            "entries": [item.to_dict() for item in entries],
            "decisions": [item.to_dict() for item in decisions],
        }
    )


def _plan_for(
    day: str,
    queue_hash: str,
    entries: Tuple[CRMFollowupQueueEntry, ...],
) -> ActionPlan:
    actions = tuple(item.to_action() for item in entries)
    if entries:
        first = entries[0]
        preview = MessageDraft("email", first.subject, first.body, first.recipient, first.language)
        risk = RiskAssessment(True, "low", ("eligible synthetic records passed policy preparation",))
    else:
        preview = MessageDraft("email", "", "", "", "en")
        risk = RiskAssessment(False, "high", ("queue contains no policy-eligible actions",))
    return ActionPlan(
        plan_id="crm-queue-{}".format(queue_hash[:16]),
        lead_id="synthetic-crm-queue",
        qualification=Qualification(
            score=0,
            decision="policy_gate_complete",
            reasons=("record-level generic policy decisions were applied automatically",),
        ),
        draft=preview,
        risk=risk,
        actions=actions,
        created_at="{}T00:00:00Z".format(day),
    )


class PolicyGatedCRMMarketingAutomation:
    """Automatically policy-gate and mock a complete synthetic CRM queue.

    Normal eligible items require no per-record human approval.  Record-level
    uncertainty is isolated as blocked or manual handoff, while systemic risk
    fails the whole eligible queue before the first mock call.  The class has no
    scheduler, network client, CRM connector, or delivery adapter.
    """

    def __init__(
        self,
        suppression: Optional[SuppressionList] = None,
        audit: Optional[AuditLog] = None,
        state_store=None,
        idempotency: Optional[InMemoryIdempotencyStore] = None,
    ) -> None:
        self.suppression = suppression or SuppressionList()
        self.audit = audit or AuditLog()
        self._authority = ApprovalAuthority()
        self.mock_adapter = MockActionAdapter()
        self._executor = ActionExecutor(
            authority=self._authority,
            adapter=self.mock_adapter,
            suppression=self.suppression,
            idempotency=idempotency or InMemoryIdempotencyStore(),
            state_store=state_store or MemoryWorkflowStateStore(),
            audit=self.audit,
        )

    @staticmethod
    def _entry_for(record: CRMMarketingRecord) -> CRMFollowupQueueEntry:
        recipient = record.recipient.strip().casefold()
        subject = "SYNTHETIC CRM FOLLOW-UP PREVIEW — NOT SENT"
        body = (
            "SYNTHETIC DRAFT — NOT SENT\n\n"
            "Caller-supplied context: {}\n\n"
            "This is a generic local simulation payload.\n\n"
            "Opt-out placeholder: unsubscribe."
        ).format(record.followup_context.strip())
        seed = {
            "record_id": record.record_id,
            "recipient": recipient,
            "subject": subject,
            "body": body,
            "language": record.language,
        }
        return CRMFollowupQueueEntry(
            action_id="crm-preview-{}".format(stable_hash(seed)[:16]),
            record_id=record.record_id,
            company=record.company.strip(),
            recipient=recipient,
            subject=subject,
            body=body,
            language=record.language.strip() or "en",
            idempotency_key=stable_hash({"kind": "crm_followup_preview", **seed}),
        )

    def prepare(
        self,
        records: Iterable[CRMMarketingRecord],
        day: str,
    ) -> CRMMarketingPrepared:
        normalized_day = _require_day(day)
        supplied = tuple(records)
        record_ids = [item.record_id.strip() for item in supplied]
        if any(not item for item in record_ids):
            raise ValueError("every CRM record requires a record_id")
        normalized_record_ids = [item.casefold() for item in record_ids]
        if len(normalized_record_ids) != len(set(normalized_record_ids)):
            raise ValueError("record_id values must be unique")

        ranked = sorted(supplied, key=lambda item: (normalize_identifier(item.recipient), item.record_id))
        seen_recipients: Dict[str, str] = {}
        entries: List[CRMFollowupQueueEntry] = []
        decisions: List[CRMQueueDecision] = []

        for record in ranked:
            recipient_key = normalize_identifier(record.recipient)
            duplicate_of = seen_recipients.get(recipient_key, "") if recipient_key else ""
            action_id = ""
            if duplicate_of:
                status = "blocked_duplicate"
                reasons = ("recipient duplicates another supplied queue item",)
            elif record.opted_out or (recipient_key and self.suppression.is_suppressed(recipient_key)):
                status = "blocked_suppressed"
                reasons = ("recipient has opted out or is suppressed",)
            elif not record.consent:
                status = "blocked_missing_consent"
                reasons = ("contact consent is not recorded",)
            elif record.policy_risk:
                status = "manual_handoff"
                reasons = ("record has a caller-declared policy risk",)
            elif not record.evidence_complete:
                status = "manual_handoff"
                reasons = ("caller-supplied evidence is incomplete",)
            elif not (
                record.company.strip()
                and record.followup_context.strip()
                and _valid_recipient(record.recipient)
            ):
                status = "manual_handoff"
                reasons = ("company, recipient, or follow-up context requires review",)
            else:
                entry = self._entry_for(record)
                entries.append(entry)
                action_id = entry.action_id
                status = "policy_eligible"
                reasons = ("record passed the generic mechanical policy gate",)

            if not duplicate_of and recipient_key:
                seen_recipients[recipient_key] = record.record_id
            decisions.append(CRMQueueDecision(record.record_id, status, reasons, action_id))

        ordered_entries = tuple(sorted(entries, key=lambda item: (item.recipient, item.record_id)))
        ordered_decisions = tuple(sorted(decisions, key=lambda item: item.record_id))
        queue_hash = _queue_hash(normalized_day, ordered_entries, ordered_decisions)
        plan = _plan_for(normalized_day, queue_hash, ordered_entries)
        prepared = CRMMarketingPrepared(normalized_day, queue_hash, ordered_entries, ordered_decisions, plan)
        self.audit.append(
            "crm_queue_prepared",
            plan.plan_id,
            "policy_gate_complete" if entries else "no_eligible_actions",
            {
                "queue_hash": queue_hash,
                "eligible_count": len(entries),
                "isolated_count": len(decisions) - len(entries),
            },
        )
        return prepared

    def _validate_prepared(self, prepared: CRMMarketingPrepared) -> None:
        try:
            normalized_day = _require_day(prepared.day)
        except ValueError as exc:
            raise PlanAlteredError("prepared queue day is invalid") from exc
        expected_hash = _queue_hash(normalized_day, prepared.entries, prepared.decisions)
        if not hmac.compare_digest(expected_hash, prepared.queue_hash):
            raise PlanAlteredError("CRM queue was modified or truncated after preparation")
        expected_plan = _plan_for(normalized_day, prepared.queue_hash, prepared.entries)
        if expected_plan.to_dict() != prepared.plan.to_dict():
            raise PlanAlteredError("CRM action plan does not match the complete prepared queue")

    def _block_integrity(self, prepared: CRMMarketingPrepared, exc: Exception) -> None:
        self.audit.append(
            "crm_queue_execution",
            prepared.plan.plan_id,
            "blocked_queue_integrity",
            {"queue_hash": prepared.queue_hash, "error_type": type(exc).__name__},
        )

    def _systemic_preflight(self, prepared: CRMMarketingPrepared, systemic_risk: bool) -> None:
        if systemic_risk:
            self.audit.append(
                "crm_policy_decision",
                prepared.plan.plan_id,
                "blocked_systemic_risk",
                {"queue_hash": prepared.queue_hash, "action_count": len(prepared.entries)},
            )
            raise RiskBlockedError("caller declared a systemic policy risk for this run")
        # Check the whole batch before authorization or any adapter call.  The
        # executor repeats this immediately before mock execution as defense in depth.
        for entry in prepared.entries:
            if self.suppression.is_suppressed(entry.recipient):
                self.audit.append(
                    "crm_policy_decision",
                    prepared.plan.plan_id,
                    "blocked_suppressed_batch",
                    {"queue_hash": prepared.queue_hash, "action_count": len(prepared.entries)},
                )
                raise RiskBlockedError("an eligible queue recipient became suppressed")

    def _authorize_policy(self, prepared: CRMMarketingPrepared) -> CRMPolicyAuthorization:
        manifest = self._authority.approve(prepared.plan, approver="automatic-policy-gate")
        public_fields = {
            "decision": "policy_authorized",
            "queue_hash": prepared.queue_hash,
            "authorized_action_ids": list(prepared.action_ids),
            "plan_hash": prepared.plan.plan_hash,
        }
        authorization_hash = stable_hash(public_fields)
        authorization = CRMPolicyAuthorization(
            authorization_id="policy-{}".format(authorization_hash[:16]),
            queue_hash=prepared.queue_hash,
            authorized_action_ids=prepared.action_ids,
            authorization_hash=authorization_hash,
            _manifest=manifest,
        )
        self.audit.append(
            "crm_policy_decision",
            prepared.plan.plan_id,
            "policy_authorized",
            {
                "authorization_id": authorization.authorization_id,
                "queue_hash": prepared.queue_hash,
                "action_count": len(prepared.entries),
            },
        )
        return authorization

    def execute_prepared(
        self,
        prepared: CRMMarketingPrepared,
        state: Optional[WorkflowState] = None,
        *,
        systemic_risk: bool = False,
    ) -> CRMMarketingRun:
        try:
            self._validate_prepared(prepared)
        except PlanAlteredError as exc:
            self._block_integrity(prepared, exc)
            raise
        if not prepared.entries:
            return CRMMarketingRun(
                status="no_eligible_actions",
                prepared=prepared,
                authorization=None,
                state=None,
                audit_records=self.audit.records,
            )
        self._systemic_preflight(prepared, systemic_risk)
        authorization = self._authorize_policy(prepared)
        workflow_state = self._executor.execute(prepared.plan, authorization._manifest, state=state)
        return CRMMarketingRun(
            status="policy_authorized",
            prepared=prepared,
            authorization=authorization,
            state=workflow_state,
            audit_records=self.audit.records,
        )

    def run(
        self,
        records: Iterable[CRMMarketingRecord],
        day: str,
        state: Optional[WorkflowState] = None,
        *,
        systemic_risk: bool = False,
    ) -> CRMMarketingRun:
        """Prepare, policy-authorize, mock, audit, and resume in one call."""

        prepared = self.prepare(records, day)
        return self.execute_prepared(prepared, state=state, systemic_risk=systemic_risk)

    def unsubscribe(self, identifier: str) -> None:
        self.suppression.unsubscribe(identifier, source="policy_gated_crm_workflow")
