import importlib

import pytest

from export_sales_copilot.core.risk import RiskPolicy
from export_sales_copilot.core.suppression import SuppressionList
from export_sales_copilot.models import ActionResult
from export_sales_copilot.modules.community_radar import CommunityRadar
from export_sales_copilot.modules.conversation_desk import ConversationDesk
from export_sales_copilot.modules.insight_engine import InsightEngine
from export_sales_copilot.modules.prospect_hunter import ProspectHunter
from export_sales_copilot.modules.social_inbox import SocialInbox
from export_sales_copilot.providers.deterministic import DeterministicProvider
from export_sales_copilot.providers.openai_provider import OpenAIProvider


def test_deterministic_provider_returns_same_draft(lead):
    qualification = ProspectHunter().qualify(lead)
    provider = DeterministicProvider()
    assert provider.draft_outreach(lead, qualification) == provider.draft_outreach(lead, qualification)


def test_prospect_hunter_qualifies_consented_complete_lead(lead):
    qualification = ProspectHunter().qualify(lead)
    assert qualification.decision == "qualified"
    assert qualification.score >= 70


def test_risk_policy_blocks_missing_consent(lead):
    from dataclasses import replace

    unconsented = replace(lead, consent=False)
    qualification = ProspectHunter().qualify(unconsented)
    draft = DeterministicProvider().draft_outreach(unconsented, qualification)
    risk = RiskPolicy().assess(unconsented, draft)
    assert risk.allowed is False
    assert any("consent" in reason for reason in risk.reasons)


def test_risk_policy_requires_opt_out(lead):
    from dataclasses import replace

    qualification = ProspectHunter().qualify(lead)
    draft = DeterministicProvider().draft_outreach(lead, qualification)
    risk = RiskPolicy().assess(lead, replace(draft, body="A factual short note."))
    assert risk.allowed is False
    assert any("opt-out" in reason for reason in risk.reasons)


def test_social_inbox_applies_unsubscribe(lead):
    suppression = SuppressionList()
    decision = SocialInbox().classify("Please unsubscribe me", lead.contact, suppression)
    assert decision.intent == "unsubscribe"
    assert decision.suppression_applied is True
    assert suppression.is_suppressed(lead.contact)


def test_social_inbox_classifies_question():
    decision = SocialInbox().classify("What is the sample price?")
    assert decision.intent == "question"


def test_community_radar_counts_signals():
    signals = CommunityRadar().scan(["Quality and delivery matter.", "Delivery update requested."])
    assert [signal.topic for signal in signals] == ["delivery", "quality"]
    assert signals[0].evidence_count == 2


def test_conversation_desk_rejects_empty_message():
    with pytest.raises(ValueError):
        ConversationDesk().draft_reply("   ")


def test_insight_engine_summarizes_mock_results():
    results = [
        ActionResult("a", "mocked", "mock"),
        ActionResult("b", "mocked", "mock"),
    ]
    summary = InsightEngine().summarize_results(results)
    assert summary == {"total_actions": 2, "status_counts": {"mocked": 2}, "mock_only": True}


def test_openai_provider_needs_key_before_lazy_import(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    imported = []

    def unexpected_import(name):
        imported.append(name)
        raise AssertionError("lazy dependency import should not happen without a key")

    monkeypatch.setattr(importlib, "import_module", unexpected_import)
    with pytest.raises(RuntimeError, match="OPENAI_API_KEY"):
        OpenAIProvider()._generate("synthetic prompt")
    assert imported == []


def test_openai_provider_requires_explicit_model_before_import(monkeypatch):
    imported = []
    monkeypatch.setenv("OPENAI_API_KEY", "synthetic-test-key")
    monkeypatch.delenv("OPENAI_MODEL", raising=False)

    def unexpected_import(name):
        imported.append(name)
        raise AssertionError("lazy dependency import should not happen without a model")

    monkeypatch.setattr(importlib, "import_module", unexpected_import)
    with pytest.raises(RuntimeError, match="OPENAI_MODEL"):
        OpenAIProvider()._generate("synthetic prompt")
    assert imported == []


def test_openai_provider_uses_responses_api(monkeypatch):
    calls = []

    class FakeResponses:
        def create(self, **kwargs):
            calls.append(kwargs)
            return type("Response", (), {"output_text": "Synthetic response"})()

    class FakeClient:
        def __init__(self, api_key):
            calls.append({"api_key_received": bool(api_key)})
            self.responses = FakeResponses()

    fake_module = type("FakeOpenAIModule", (), {"OpenAI": FakeClient})
    monkeypatch.setenv("OPENAI_API_KEY", "synthetic-test-key")
    monkeypatch.setenv("OPENAI_MODEL", "account-configured-model")
    monkeypatch.setattr(importlib, "import_module", lambda name: fake_module)

    assert OpenAIProvider()._generate("Synthetic prompt") == "Synthetic response"
    assert calls[-1] == {
        "model": "account-configured-model",
        "input": "Synthetic prompt",
    }


def test_openai_reply_redacts_pii_before_generation(monkeypatch):
    provider = OpenAIProvider()
    captured = []
    monkeypatch.setattr(provider, "_generate", lambda prompt: captured.append(prompt) or "Safe reply")
    result = provider.draft_reply("Contact buyer@example.invalid or +1 202 555 0188")
    assert result == "Safe reply"
    assert "buyer@example.invalid" not in captured[0]
    assert "+1 202 555 0188" not in captured[0]
    assert "REDACTED" in captured[0]
