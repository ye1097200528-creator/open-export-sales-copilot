"""Build local CRM-note actions; execution remains approval-gated and mocked."""

from __future__ import annotations

from ..models import Action, Lead, Qualification, stable_hash


class CRMFollowup:
    def build_action(self, lead: Lead, qualification: Qualification) -> Action:
        action_id = "{}:crm-note".format(lead.lead_id)
        payload = {
            "lead_id": lead.lead_id,
            "qualification": qualification.decision,
            "score": qualification.score,
            "next_step": "human_review",
        }
        return Action(
            action_id=action_id,
            kind="crm_note",
            target=lead.contact.contact_id,
            payload=payload,
            idempotency_key=stable_hash({"action_id": action_id, "payload": payload}),
            requires_approval=True,
        )
