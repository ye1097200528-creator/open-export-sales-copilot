"""Generic consent, privacy, and claim checks applied before approval."""

from __future__ import annotations

from typing import List, Optional

from ..models import Lead, MessageDraft, RiskAssessment
from .suppression import SuppressionList


class RiskPolicy:
    HIGH_RISK_TERMS = (
        "guaranteed results",
        "risk-free",
        "password",
        "passport number",
        "credit card number",
        "social security number",
    )

    def assess(
        self,
        lead: Lead,
        draft: MessageDraft,
        suppression: Optional[SuppressionList] = None,
    ) -> RiskAssessment:
        reasons: List[str] = []
        if not lead.consent:
            reasons.append("contact consent is not recorded")
        if not draft.recipient.strip():
            reasons.append("message recipient is missing")
        if draft.channel.casefold() == "email" and "@" not in draft.recipient:
            reasons.append("email recipient is invalid")
        if suppression is not None and suppression.is_suppressed(lead.contact):
            reasons.append("contact is suppressed")
        combined = "{} {}".format(draft.subject, draft.body).casefold()
        if any(term in combined for term in self.HIGH_RISK_TERMS):
            reasons.append("draft contains a prohibited sensitive-data request or unverifiable claim")
        if "unsubscribe" not in combined and "opt out" not in combined:
            reasons.append("draft does not include an opt-out instruction")
        if reasons:
            return RiskAssessment(allowed=False, level="high", reasons=tuple(reasons))
        return RiskAssessment(allowed=True, level="low", reasons=("consent and generic safety checks passed",))
