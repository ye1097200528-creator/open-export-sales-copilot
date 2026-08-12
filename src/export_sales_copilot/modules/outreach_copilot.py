"""Assemble reviewable outreach plans without performing actions."""

from __future__ import annotations

from typing import Callable

from ..models import (
    Action,
    ActionPlan,
    Lead,
    MessageDraft,
    Qualification,
    RiskAssessment,
    stable_hash,
    utc_now,
)
from .crm_followup import CRMFollowup


class OutreachCopilot:
    def __init__(self, clock: Callable[[], str] = utc_now, crm_followup: CRMFollowup = None) -> None:
        self._clock = clock
        self.crm_followup = crm_followup or CRMFollowup()

    def build_plan(
        self,
        lead: Lead,
        qualification: Qualification,
        draft: MessageDraft,
        risk: RiskAssessment,
    ) -> ActionPlan:
        message_action_id = "{}:outreach-preview".format(lead.lead_id)
        message_payload = {
            "channel": draft.channel,
            "subject": draft.subject,
            "body": draft.body,
            "language": draft.language,
            "delivery": "mock_only",
        }
        message_action = Action(
            action_id=message_action_id,
            kind="outreach_preview",
            target=draft.recipient,
            payload=message_payload,
            idempotency_key=stable_hash({"action_id": message_action_id, "payload": message_payload}),
            requires_approval=True,
        )
        crm_action = self.crm_followup.build_action(lead, qualification)
        plan_seed = {
            "lead_id": lead.lead_id,
            "qualification": qualification.to_dict(),
            "draft": draft.to_dict(),
            "risk": risk.to_dict(),
        }
        return ActionPlan(
            plan_id="plan-{}".format(stable_hash(plan_seed)[:16]),
            lead_id=lead.lead_id,
            qualification=qualification,
            draft=draft,
            risk=risk,
            actions=(crm_action, message_action),
            created_at=self._clock(),
        )
