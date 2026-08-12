from dataclasses import replace

import pytest

from export_sales_copilot.models import ActionPlan, Lead, stable_hash
from export_sales_copilot.modules.lead_intake import LeadIntake


def test_lead_round_trip(lead):
    assert Lead.from_dict(lead.to_dict()) == lead


def test_plan_round_trip_preserves_hash(prepared):
    restored = ActionPlan.from_dict(prepared.plan.to_dict())
    assert restored == prepared.plan
    assert restored.plan_hash == prepared.plan.plan_hash


def test_plan_hash_changes_when_draft_changes(prepared):
    changed_draft = replace(prepared.plan.draft, body=prepared.plan.draft.body + " Changed.")
    changed = replace(prepared.plan, draft=changed_draft)
    assert changed.plan_hash != prepared.plan.plan_hash


def test_stable_hash_ignores_mapping_insertion_order():
    assert stable_hash({"a": 1, "b": 2}) == stable_hash({"b": 2, "a": 1})


def test_lead_intake_generates_stable_ids():
    data = {
        "company": "Fictional Parts Co",
        "email": "buyer@example.invalid",
        "need": "sample information",
        "source": "manual",
        "consent": True,
    }
    first = LeadIntake().ingest(data)
    second = LeadIntake().ingest(data)
    assert first.lead_id == second.lead_id
    assert first.contact.contact_id == second.contact.contact_id


def test_lead_intake_requires_business_context():
    with pytest.raises(ValueError, match="company"):
        LeadIntake().ingest({"need": "sample", "source": "manual"})


def test_lead_intake_parses_false_string_as_false():
    lead = LeadIntake().ingest(
        {"company": "Example Co", "need": "sample", "source": "manual", "consent": "false"}
    )
    assert lead.consent is False


def test_lead_intake_sorts_and_deduplicates_tags():
    lead = LeadIntake().ingest(
        {
            "company": "Example Co",
            "need": "sample",
            "source": "manual",
            "tags": "beta, alpha, beta",
        }
    )
    assert lead.tags == ("alpha", "beta")
