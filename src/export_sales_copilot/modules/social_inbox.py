"""Classify inbound text and apply explicit unsubscribe requests."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

from ..core.suppression import SuppressionList
from ..models import Contact


@dataclass(frozen=True)
class InboxDecision:
    intent: str
    confidence: float
    suppression_applied: bool = False

    def to_dict(self):
        return {
            "intent": self.intent,
            "confidence": self.confidence,
            "suppression_applied": self.suppression_applied,
        }


class SocialInbox:
    UNSUBSCRIBE_PATTERN = re.compile(
        r"\b(?:unsubscribe|stop|opt[ -]?out|remove me|do not contact)\b|退订|不要联系",
        re.IGNORECASE,
    )

    def classify(
        self,
        text: str,
        contact: Optional[Contact] = None,
        suppression: Optional[SuppressionList] = None,
    ) -> InboxDecision:
        normalized = text.strip().casefold()
        if self.UNSUBSCRIBE_PATTERN.search(normalized):
            applied = contact is not None and suppression is not None
            if applied:
                suppression.unsubscribe(contact, source="social_inbox")
            return InboxDecision("unsubscribe", 1.0, applied)
        if "?" in text or any(term in normalized for term in ("how", "what", "price", "quote")):
            return InboxDecision("question", 0.8)
        if any(term in normalized for term in ("thanks", "thank you", "谢谢")):
            return InboxDecision("acknowledgement", 0.8)
        return InboxDecision("review", 0.5)
