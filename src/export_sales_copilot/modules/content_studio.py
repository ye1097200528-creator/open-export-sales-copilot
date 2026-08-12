"""Draft-only content orchestration."""

from __future__ import annotations

from ..models import Lead, MessageDraft, Qualification
from ..providers.base import DraftProvider
from ..providers.deterministic import DeterministicProvider


class ContentStudio:
    def __init__(self, provider: DraftProvider = None) -> None:
        self.provider = provider or DeterministicProvider()

    def draft_outreach(self, lead: Lead, qualification: Qualification) -> MessageDraft:
        return self.provider.draft_outreach(lead, qualification)
