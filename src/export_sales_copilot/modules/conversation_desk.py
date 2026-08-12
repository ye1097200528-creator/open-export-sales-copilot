"""Inbound response drafting only."""

from __future__ import annotations

from ..providers.base import DraftProvider
from ..providers.deterministic import DeterministicProvider


class ConversationDesk:
    def __init__(self, provider: DraftProvider = None) -> None:
        self.provider = provider or DeterministicProvider()

    def draft_reply(self, inbound_text: str, language: str = "en") -> str:
        if not inbound_text.strip():
            raise ValueError("inbound text is required")
        return self.provider.draft_reply(inbound_text, language=language)
