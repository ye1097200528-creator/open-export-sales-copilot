from dataclasses import replace

import pytest

from export_sales_copilot.core.errors import PlanAlteredError, RiskBlockedError
from export_sales_copilot.workflows import (
    CRMMarketingRecord,
    DailyTargetAccountAutomation,
    PolicyGatedCRMMarketingAutomation,
    PublicEvidence,
    TargetAccountCandidate,
)

DAY = "2026-01-15"


def evidence(path="account-a", fact="A caller-supplied public fact."):
    return PublicEvidence("https://{}.example.invalid/about".format(path), fact, DAY)


def candidate(
    candidate_id="candidate-a",
    company="Synthetic Account A",
    domain="account-a.example.invalid",
    category="example-category",
    conditions=("example-condition",),
    supplied_evidence=None,
):
    return TargetAccountCandidate(
        candidate_id=candidate_id,
        company=company,
        domain=domain,
        category=category,
        target_conditions=conditions,
        evidence=(evidence(candidate_id),) if supplied_evidence is None else supplied_evidence,
    )


def crm_record(
    record_id="record-a",
    company="Synthetic Account A",
    recipient="team-a@example.invalid",
    context="a synthetic context supplied to the local fixture",
    **changes
):
    values = {
        "record_id": record_id,
        "company": company,
        "recipient": recipient,
        "followup_context": context,
        "consent": True,
    }
    values.update(changes)
    return CRMMarketingRecord(**values)


def test_research_automation_blocks_missing_evidence():
    plan = DailyTargetAccountAutomation().run(
        [candidate(supplied_evidence=())],
        DAY,
    )
    assert plan.eligible_candidate_ids == ()
    assert plan.decisions[0].review_status == "manual_handoff"
    assert plan.external_effects == "none"


def test_research_automation_deduplicates_company_and_domain():
    supplied = [
        candidate("canonical", "Synthetic Account", "synthetic.example.invalid"),
        candidate("same-company", " synthetic-account ", "other.example.invalid"),
        candidate("same-domain", "Other Account", "https://www.synthetic.example.invalid/path"),
    ]
    decisions = {
        item.candidate_id: item
        for item in DailyTargetAccountAutomation().run(supplied, DAY).decisions
    }
    assert decisions["canonical"].review_status == "policy_eligible"
    assert decisions["same-company"].review_status == "blocked_duplicate"
    assert decisions["same-domain"].review_status == "blocked_duplicate"


def test_research_automation_is_deterministic_and_grouped():
    first = candidate("candidate-a")
    second = candidate(
        "candidate-b",
        "Synthetic Account B",
        "account-b.example.invalid",
        "example-category",
        ("condition-b", "example-condition"),
    )
    workflow = DailyTargetAccountAutomation()
    forward = workflow.run([first, second], DAY)
    reverse = workflow.run([second, first], DAY)
    assert forward.to_dict() == reverse.to_dict()
    groups = {(item.category, item.target_condition): item.candidate_ids for item in forward.groups}
    assert groups[("example-category", "example-condition")] == (
        "candidate-a",
        "candidate-b",
    )


def test_research_automation_never_uses_network(monkeypatch):
    import socket

    monkeypatch.setattr(
        socket,
        "socket",
        lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError("network attempted")),
    )
    plan = DailyTargetAccountAutomation().run([candidate()], DAY)
    assert plan.eligible_candidate_ids == ("candidate-a",)


def test_crm_normal_queue_is_automatically_policy_authorized_and_mocked():
    workflow = PolicyGatedCRMMarketingAutomation()
    assert not hasattr(workflow, "approve")

    result = workflow.run([crm_record()], DAY)

    assert result.status == "policy_authorized"
    assert result.authorization is not None
    assert result.authorization.queue_hash == result.prepared.queue_hash
    assert result.authorization.authorized_action_ids == result.prepared.action_ids
    assert result.authorization.to_dict()["decision"] == "policy_authorized"
    assert result.state is not None and result.state.stage == "completed"
    assert workflow.mock_adapter.calls == list(result.prepared.action_ids)
    decisions = [item["decision"] for item in result.audit_records]
    assert "policy_authorized" in decisions
    assert "completed_mock_only" in decisions


def test_crm_anomalies_are_isolated_while_eligible_item_runs():
    workflow = PolicyGatedCRMMarketingAutomation()
    result = workflow.run(
        [
            crm_record("good", recipient="good@example.invalid"),
            crm_record("missing-evidence", recipient="evidence@example.invalid", evidence_complete=False),
            crm_record("policy-risk", recipient="risk@example.invalid", policy_risk=True),
            crm_record("missing-consent", recipient="consent@example.invalid", consent=False),
        ],
        DAY,
    )
    decisions = {item.record_id: item.status for item in result.prepared.decisions}
    assert decisions == {
        "good": "policy_eligible",
        "missing-consent": "blocked_missing_consent",
        "missing-evidence": "manual_handoff",
        "policy-risk": "manual_handoff",
    }
    assert len(workflow.mock_adapter.calls) == 1


def test_crm_all_anomalies_produce_no_authorization_or_mock():
    workflow = PolicyGatedCRMMarketingAutomation()
    result = workflow.run(
        [crm_record("risk", policy_risk=True), crm_record("no-consent", consent=False)],
        DAY,
    )
    assert result.status == "no_eligible_actions"
    assert result.authorization is None
    assert result.state is None
    assert workflow.mock_adapter.calls == []


def test_crm_rejects_duplicate_record_ids_instead_of_overwriting():
    workflow = PolicyGatedCRMMarketingAutomation()
    with pytest.raises(ValueError, match="record_id values must be unique"):
        workflow.run(
            [
                crm_record("Record-A", recipient="first@example.invalid"),
                crm_record("record-a", recipient="second@example.invalid"),
            ],
            DAY,
        )


def test_crm_recipient_dedupe_is_deterministic():
    first = crm_record("record-a", recipient="TEAM@example.invalid")
    second = crm_record("record-b", recipient="team@example.invalid")
    workflow = PolicyGatedCRMMarketingAutomation()
    prepared = workflow.prepare([second, first], DAY)
    decisions = {item.record_id: item.status for item in prepared.decisions}
    assert len(prepared.entries) == 1
    assert decisions == {"record-a": "policy_eligible", "record-b": "blocked_duplicate"}


def test_crm_systemic_risk_fails_closed_before_first_mock():
    workflow = PolicyGatedCRMMarketingAutomation()
    with pytest.raises(RiskBlockedError, match="systemic"):
        workflow.run(
            [
                crm_record("record-a", recipient="a@example.invalid"),
                crm_record("record-b", recipient="b@example.invalid"),
            ],
            DAY,
            systemic_risk=True,
        )
    assert workflow.mock_adapter.calls == []
    decisions = [item["decision"] for item in workflow.audit.records]
    assert "blocked_systemic_risk" in decisions
    assert "policy_authorized" not in decisions


def test_crm_unsubscribe_blocks_whole_batch_before_first_mock():
    workflow = PolicyGatedCRMMarketingAutomation()
    prepared = workflow.prepare(
        [
            crm_record("record-a", recipient="a@example.invalid"),
            crm_record("record-b", recipient="b@example.invalid"),
        ],
        DAY,
    )
    workflow.unsubscribe("b@example.invalid")
    with pytest.raises(RiskBlockedError, match="suppressed"):
        workflow.execute_prepared(prepared)
    assert workflow.mock_adapter.calls == []
    assert workflow.audit.records[-1]["decision"] == "blocked_suppressed_batch"


@pytest.mark.parametrize("mutation", ["truncate", "modify", "decision", "plan"])
def test_crm_prepared_queue_tampering_is_blocked(mutation):
    workflow = PolicyGatedCRMMarketingAutomation()
    prepared = workflow.prepare(
        [
            crm_record("record-a", recipient="a@example.invalid"),
            crm_record("record-b", recipient="b@example.invalid"),
        ],
        DAY,
    )
    if mutation == "truncate":
        altered = replace(prepared, entries=prepared.entries[:-1])
    elif mutation == "modify":
        changed_entry = replace(prepared.entries[0], body="tampered after policy preparation")
        altered = replace(prepared, entries=(changed_entry,) + prepared.entries[1:])
    elif mutation == "decision":
        changed_decision = replace(prepared.decisions[0], status="manual_handoff")
        altered = replace(
            prepared,
            decisions=(changed_decision,) + prepared.decisions[1:],
        )
    else:
        altered = replace(prepared, plan=replace(prepared.plan, lead_id="altered-plan"))
    with pytest.raises(PlanAlteredError):
        workflow.execute_prepared(altered)
    assert workflow.mock_adapter.calls == []
    assert workflow.audit.records[-1]["decision"] == "blocked_queue_integrity"


def test_crm_resume_is_idempotent():
    workflow = PolicyGatedCRMMarketingAutomation()
    records = [crm_record()]
    first = workflow.run(records, DAY)
    second = workflow.run(records, DAY, state=first.state)
    assert first.prepared.queue_hash == second.prepared.queue_hash
    assert first.state is not None and second.state is not None
    assert first.state.completed_action_ids == second.state.completed_action_ids
    assert workflow.mock_adapter.calls == list(first.prepared.action_ids)
    assert second.state.attempts == 2


def test_crm_automation_never_uses_network(monkeypatch):
    import socket

    monkeypatch.setattr(
        socket,
        "socket",
        lambda *args, **kwargs: (_ for _ in ()).throw(AssertionError("network attempted")),
    )
    result = PolicyGatedCRMMarketingAutomation().run([crm_record()], DAY)
    assert result.status == "policy_authorized"
    assert result.to_dict()["external_delivery"] is False
