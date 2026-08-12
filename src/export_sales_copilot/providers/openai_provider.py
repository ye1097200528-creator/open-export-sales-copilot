"""Optional OpenAI drafting provider with lazy imports and environment-only config."""

from __future__ import annotations

import importlib
import os

from ..models import Lead, MessageDraft, Qualification


class OpenAIProvider:
    """Generate text only; this provider has no action or delivery capability."""

    name = "openai"

    def __init__(self, model_env: str = "OPENAI_MODEL", api_key_env: str = "OPENAI_API_KEY") -> None:
        self.model_env = model_env
        self.api_key_env = api_key_env

    def _generate(self, prompt: str) -> str:
        api_key = os.environ.get(self.api_key_env, "").strip()
        if not api_key:
            raise RuntimeError("{} is required for the optional OpenAI provider".format(self.api_key_env))
        model = os.environ.get(self.model_env, "").strip()
        if not model:
            raise RuntimeError(
                "{} is required; choose a model available to your OpenAI project".format(
                    self.model_env
                )
            )
        try:
            openai = importlib.import_module("openai")
        except ImportError as exc:
            raise RuntimeError("install the 'openai' optional dependency to use OpenAIProvider") from exc
        client = openai.OpenAI(api_key=api_key)
        response = client.responses.create(model=model, input=prompt)
        output_text = getattr(response, "output_text", "")
        if not isinstance(output_text, str) or not output_text.strip():
            raise RuntimeError("OpenAI provider returned no text")
        return output_text.strip()

    def draft_outreach(self, lead: Lead, qualification: Qualification) -> MessageDraft:
        from ..core.privacy import redact_text

        # Deliberately omit direct identifiers (email, phone, full contact name).
        prompt = (
            "Draft a concise B2B follow-up email body. Avoid unverifiable claims, "
            "pressure, and sensitive personal data. Include an unsubscribe sentence.\n"
            "Company context: {}\nNeed: {}\nQualification: {}"
        ).format(redact_text(lead.contact.company), redact_text(lead.need), qualification.decision)
        body = self._generate(prompt)
        return MessageDraft(
            channel="email",
            subject="Follow-up for {}".format(lead.contact.company or "your team"),
            body=body,
            recipient=lead.contact.email,
            language="en",
        )

    def draft_reply(self, inbound_text: str, language: str = "en") -> str:
        from ..core.privacy import redact_text

        prompt = (
            "Draft a concise, factual customer-service reply in language '{}'. "
            "Do not make commitments or send anything. Message: {}"
        ).format(language, redact_text(inbound_text))
        return self._generate(prompt)
