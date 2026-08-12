"""Dependency-free deterministic copy provider suitable for demos and tests."""

from __future__ import annotations

from ..models import Lead, MessageDraft, Qualification


class DeterministicProvider:
    name = "deterministic"

    def draft_outreach(self, lead: Lead, qualification: Qualification) -> MessageDraft:
        contact_name = lead.contact.name.strip() or "there"
        company = lead.contact.company.strip() or "your team"
        need = lead.need.strip() or "your current sourcing priorities"
        subject = "A practical follow-up for {}".format(company)
        body = (
            "Hello {},\n\n"
            "Thank you for sharing your interest in {}. We prepared a short, "
            "non-binding overview for {} to review. If this is relevant, a human "
            "team member can answer questions or adjust the scope.\n\n"
            "If you prefer not to receive follow-ups, reply unsubscribe."
        ).format(contact_name, need, company)
        return MessageDraft(
            channel="email",
            subject=subject,
            body=body,
            recipient=lead.contact.email,
            language="en",
        )

    def draft_reply(self, inbound_text: str, language: str = "en") -> str:
        if language.casefold().startswith("zh"):
            return "感谢您的来信。我们已记录您的问题，团队成员会在确认信息后回复。"
        return "Thank you for your message. We have recorded your question, and a team member will reply after reviewing the details."
