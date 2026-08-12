import json
from dataclasses import replace

import pytest

from export_sales_copilot.core.approval import ApprovalAuthority
from export_sales_copilot.core.audit import AuditLog
from export_sales_copilot.core.errors import (
    ApprovalRequiredError,
    DuplicateActionError,
    ManifestInvalidError,
    PlanAlteredError,
    RiskBlockedError,
    StateConflictError,
    SuppressedContactError,
    UnsafeAdapterError,
)
from export_sales_copilot.core.execution import ActionExecutor, MockActionAdapter
from export_sales_copilot.core.state import JsonWorkflowStateStore, MemoryWorkflowStateStore
from export_sales_copilot.core.suppression import SuppressionList
from export_sales_copilot.models import ActionResult, RiskAssessment, WorkflowState


def test_no_send_without_approval(prepared):
    adapter = MockActionAdapter()
    audit = AuditLog()
    executor = ActionExecutor(adapter=adapter, audit=audit)
    with pytest.raises(ApprovalRequiredError):
        executor.execute(prepared.plan, None)
    assert adapter.calls == []
    assert audit.records[-1]["decision"] == "blocked_no_approval"


def test_altered_plan_blocked(prepared):
    authority = ApprovalAuthority()
    manifest = authority.approve(prepared.plan, "test-reviewer")
    changed_draft = replace(prepared.plan.draft, subject="Changed after approval")
    altered = replace(prepared.plan, draft=changed_draft)
    adapter = MockActionAdapter()
    with pytest.raises(PlanAlteredError):
        ActionExecutor(authority=authority, adapter=adapter).execute(altered, manifest)
    assert adapter.calls == []


def test_tampered_manifest_checksum_blocked(prepared):
    authority = ApprovalAuthority()
    manifest = authority.approve(prepared.plan, "test-reviewer")
    tampered = replace(manifest, approver="different-reviewer")
    with pytest.raises(ManifestInvalidError, match="checksum"):
        ActionExecutor(authority=authority).execute(prepared.plan, tampered)


def test_partial_approval_blocked(prepared):
    authority = ApprovalAuthority()
    manifest = authority.approve(
        prepared.plan,
        "test-reviewer",
        approved_action_ids=(prepared.plan.actions[0].action_id,),
    )
    with pytest.raises(ManifestInvalidError, match="missing"):
        ActionExecutor(authority=authority).execute(prepared.plan, manifest)


def test_risk_blocked_even_with_approval(prepared):
    blocked_plan = replace(
        prepared.plan,
        risk=RiskAssessment(False, "high", ("synthetic risk",)),
    )
    authority = ApprovalAuthority()
    manifest = authority.approve(blocked_plan, "test-reviewer")
    adapter = MockActionAdapter()
    with pytest.raises(RiskBlockedError):
        ActionExecutor(authority=authority, adapter=adapter).execute(blocked_plan, manifest)
    assert adapter.calls == []


def test_unsubscribe_blocks(prepared):
    authority = ApprovalAuthority()
    manifest = authority.approve(prepared.plan, "test-reviewer")
    suppression = SuppressionList()
    suppression.unsubscribe(prepared.lead.contact)
    adapter = MockActionAdapter()
    with pytest.raises(SuppressedContactError):
        ActionExecutor(
            authority=authority,
            adapter=adapter,
            suppression=suppression,
        ).execute(prepared.plan, manifest)
    assert adapter.calls == []


def test_suppression_normalizes_email_case():
    suppression = SuppressionList()
    suppression.suppress(" Person@Example.Invalid ")
    assert suppression.is_suppressed("person@example.invalid")


def test_duplicate_idempotency_key_blocked(prepared):
    duplicate = replace(
        prepared.plan.actions[1],
        idempotency_key=prepared.plan.actions[0].idempotency_key,
    )
    plan = replace(prepared.plan, actions=(prepared.plan.actions[0], duplicate))
    authority = ApprovalAuthority()
    manifest = authority.approve(plan, "test-reviewer")
    with pytest.raises(DuplicateActionError):
        ActionExecutor(authority=authority).execute(plan, manifest)


def test_approved_execution_is_mock_only(prepared):
    authority = ApprovalAuthority()
    manifest = authority.approve(prepared.plan, "test-reviewer")
    adapter = MockActionAdapter()
    state = ActionExecutor(authority=authority, adapter=adapter).execute(prepared.plan, manifest)
    assert state.stage == "completed"
    assert adapter.calls == [action.action_id for action in prepared.plan.actions]
    assert all(result.adapter == "mock" for result in state.results.values())
    assert all(result.status == "mocked" for result in state.results.values())


class LiveAdapter:
    name = "live"
    external_side_effects = True

    def __init__(self):
        self.calls = []

    def execute(self, action):
        self.calls.append(action.action_id)
        return ActionResult(action.action_id, "sent", self.name)


def test_live_adapter_is_blocked(prepared):
    authority = ApprovalAuthority()
    manifest = authority.approve(prepared.plan, "test-reviewer")
    adapter = LiveAdapter()
    audit = AuditLog()
    with pytest.raises(UnsafeAdapterError):
        ActionExecutor(authority=authority, adapter=adapter, audit=audit).execute(prepared.plan, manifest)
    assert adapter.calls == []
    assert audit.records[-1]["decision"] == "blocked_unsafe_adapter"


class UndeclaredAdapter:
    name = "unknown"

    def execute(self, action):
        raise AssertionError("undeclared adapter must never be called")


def test_adapter_without_capability_declaration_is_blocked(prepared):
    authority = ApprovalAuthority()
    manifest = authority.approve(prepared.plan, "test-reviewer")
    with pytest.raises(UnsafeAdapterError):
        ActionExecutor(authority=authority, adapter=UndeclaredAdapter()).execute(prepared.plan, manifest)


def test_idempotent_resume(prepared):
    authority = ApprovalAuthority()
    manifest = authority.approve(prepared.plan, "test-reviewer")
    adapter = MockActionAdapter()
    executor = ActionExecutor(authority=authority, adapter=adapter)
    first = executor.execute(prepared.plan, manifest)
    second = executor.execute(prepared.plan, manifest)
    assert second.completed_action_ids == first.completed_action_ids
    assert adapter.calls == [action.action_id for action in prepared.plan.actions]
    assert second.attempts == 2


class FailOnceAdapter:
    name = "test-mock"
    external_side_effects = False

    def __init__(self):
        self.calls = []
        self.failed = False

    def execute(self, action):
        self.calls.append(action.action_id)
        if action.kind == "outreach_preview" and not self.failed:
            self.failed = True
            raise RuntimeError("synthetic interruption")
        return ActionResult(action.action_id, "mocked", self.name)


def test_partial_workflow_resumes_without_repeating_completed_action(prepared):
    authority = ApprovalAuthority()
    manifest = authority.approve(prepared.plan, "test-reviewer")
    adapter = FailOnceAdapter()
    state_store = MemoryWorkflowStateStore()
    executor = ActionExecutor(
        authority=authority,
        adapter=adapter,
        state_store=state_store,
    )
    with pytest.raises(RuntimeError, match="interruption"):
        executor.execute(prepared.plan, manifest)
    partial = state_store.load(prepared.plan.plan_id)
    assert partial.stage == "partial"
    assert partial.completed_action_ids == [prepared.plan.actions[0].action_id]
    completed = executor.execute(prepared.plan, manifest)
    assert completed.stage == "completed"
    assert adapter.calls.count(prepared.plan.actions[0].action_id) == 1


def test_state_for_different_plan_hash_is_blocked(prepared):
    authority = ApprovalAuthority()
    manifest = authority.approve(prepared.plan, "test-reviewer")
    state = WorkflowState(workflow_id=prepared.plan.plan_id, plan_hash="wrong-hash")
    with pytest.raises(StateConflictError):
        ActionExecutor(authority=authority).execute(prepared.plan, manifest, state=state)


def test_json_state_store_round_trip(tmp_path):
    store = JsonWorkflowStateStore(tmp_path / "workflow-state.json")
    state = WorkflowState(workflow_id="workflow-test", plan_hash="hash-test", attempts=2)
    store.save(state)
    assert store.load("workflow-test").to_dict() == state.to_dict()
    assert store.load("another-workflow") is None


def test_pii_redacted():
    audit = AuditLog(clock=lambda: "2026-01-01T00:00:00Z")
    audit.append(
        "privacy_test",
        "workflow-test",
        "recorded",
        {
            "contact": {
                "name": "Taylor Example",
                "email": "taylor@example.invalid",
                "phone": "+1 202 555 0123",
            },
            "summary": "Email taylor@example.invalid or call +1 202 555 0123.",
        },
    )
    serialized = json.dumps(audit.records)
    assert "Taylor Example" not in serialized
    assert "taylor@example.invalid" not in serialized
    assert "+1 202 555 0123" not in serialized
    assert "REDACTED" in serialized


def test_audit_chain_persists_and_reloads(tmp_path):
    path = tmp_path / "audit.jsonl"
    first = AuditLog(path, clock=lambda: "2026-01-01T00:00:00Z")
    first.append("one", "workflow-test", "reviewed")
    first.append("two", "workflow-test", "approved")
    second = AuditLog(path, clock=lambda: "2026-01-01T00:00:01Z")
    assert second.verify() is True
    assert [record["sequence"] for record in second.records] == [1, 2]
    assert second.records[1]["previous_hash"] == second.records[0]["record_hash"]


def test_audit_detects_file_tampering(tmp_path):
    path = tmp_path / "audit.jsonl"
    audit = AuditLog(path, clock=lambda: "2026-01-01T00:00:00Z")
    audit.append("one", "workflow-test", "reviewed", {"count": 1})
    changed = path.read_text(encoding="utf-8").replace('"count":1', '"count":2')
    path.write_text(changed, encoding="utf-8")
    with pytest.raises(ValueError, match="audit chain"):
        AuditLog(path)


def test_audit_records_decision(prepared):
    authority = ApprovalAuthority()
    audit = AuditLog()
    manifest = authority.approve(prepared.plan, "test-reviewer")
    ActionExecutor(authority=authority, audit=audit).execute(prepared.plan, manifest)
    decisions = [record["decision"] for record in audit.records]
    assert "completed_mock_only" in decisions
    assert decisions.count("mock_executed") == len(prepared.plan.actions)
