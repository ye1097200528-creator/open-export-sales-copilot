"""Provider boundary used by content modules."""

from __future__ import annotations

from typing import Protocol

from ..models import Lead, MessageDraft, Qualification


class DraftProvider(Protocol):
    name: str

    def draft_outreach(self, lead: Lead, qualification: Qualification) -> MessageDraft:
        ...

    def draft_reply(self, inbound_text: str, language: str = "en") -> str:
        ...
