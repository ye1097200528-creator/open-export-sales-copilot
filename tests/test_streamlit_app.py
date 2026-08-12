import html
import re
from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def _assert_no_live_execution_buttons(app: AppTest) -> None:
    forbidden = re.compile(r"\b(send|post|schedule|sync to crm)\b", re.IGNORECASE)
    labels = [button.label for button in app.button]
    assert not [label for label in labels if forbidden.search(label)], labels


def _click(app: AppTest, label: str) -> None:
    _assert_no_live_execution_buttons(app)
    matches = [button for button in app.button if button.label == label]
    assert matches, "missing button {!r}; found {!r}".format(
        label, [button.label for button in app.button]
    )
    matches[0].click().run()
    assert not app.exception
    _assert_no_live_execution_buttons(app)


def test_daily_workbench_is_explicit_and_preserves_product_map() -> None:
    app = AppTest.from_file(str(APP_PATH), default_timeout=30).run()
    assert not app.exception

    rendered = html.unescape("\n".join(str(item.value) for item in app.markdown))
    assert "Automated daily prospecting" in rendered
    assert "每日定向找客户自动化" in rendered
    assert "One-shot automation · deterministic policy gate" in rendered
    assert "一次启动 · 确定性策略门禁" in rendered
    assert "no live crawling, contact, outreach, timer, or CRM write" in rendered
    assert "无真实抓取、联系、外联、定时器或 CRM 写入" in rendered

    assert "Policy-gated CRM marketing automation" in rendered
    assert "CRM自动营销" in rendered
    assert "no live contact, send, post, timer, or CRM write" in rendered
    assert "无真实联系、发送、发布、定时器或 CRM 写入" in rendered
    assert "exceptions pause for human handoff" in rendered
    assert "Human-approved CRM marketing" not in rendered
    assert "Human approval" not in rendered

    assert rendered.count('class="workbench-card ') == 2
    assert rendered.count('class="module-card"') == 10
    assert rendered.count('class="workflow-card"') == 4
    assert rendered.count('class="step ') == 7
    assert "10-module product map" in rendered
    assert "4 reference journeys" in rendered
    assert "1 interactive journey" in rendered
    _assert_no_live_execution_buttons(app)


def test_one_start_runs_complete_automation_without_external_effects() -> None:
    app = AppTest.from_file(str(APP_PATH), default_timeout=30).run()
    assert not app.exception
    _assert_no_live_execution_buttons(app)

    _click(app, "Run full synthetic automation")

    assert app.session_state["journey_stage"] == 6
    assert app.session_state["automation_completed"] is True
    assert app.session_state["audit_finalized"] is True
    assert app.session_state["policy_authorized"] is True
    assert app.session_state["policy_decision"]["decision"] == "policy_authorized_mock"
    assert app.session_state["policy_decision"]["human_handoff_required"] is False
    assert len(app.session_state["mock_actions"]) == 3
    assert len(app.session_state["audit_events"]) == 9
    assert any(
        event["decision"] == "policy_authorized_mock"
        for event in app.session_state["audit_events"]
    )
    assert all(
        event["external_effect"] == "none"
        for event in app.session_state["audit_events"]
    )
    _assert_no_live_execution_buttons(app)


def test_stage_inspector_uses_policy_gate_without_human_approval() -> None:
    app = AppTest.from_file(str(APP_PATH), default_timeout=30).run()
    assert not app.exception

    _click(app, "Inspect stage by stage")
    _click(app, "Prepare qualification")
    _click(app, "Create email and social drafts")
    _click(app, "Run privacy & risk checks")
    _click(app, "Run deterministic policy gate")
    _click(app, "Complete synthetic journey")

    assert app.session_state["audit_finalized"] is True
    assert app.session_state["policy_authorized"] is True
    assert app.session_state["policy_decision"]["decision"] == "policy_authorized_mock"
    assert len(app.session_state["audit_events"]) == 9
    assert all(
        event["external_effect"] == "none"
        for event in app.session_state["audit_events"]
    )
    assert not [button for button in app.button if "Approve" in button.label]
    _assert_no_live_execution_buttons(app)
