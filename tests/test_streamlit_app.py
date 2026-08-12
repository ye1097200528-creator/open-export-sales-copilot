import html
import json
import re
from copy import deepcopy
from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def _rendered(app: AppTest) -> str:
    values = [str(item.value) for item in app.markdown]
    values.extend(str(item.value) for item in app.caption)
    values.extend(str(item.value) for item in app.info)
    values.extend(str(item.value) for item in app.warning)
    values.extend(str(item.value) for item in app.success)
    return html.unescape("\n".join(values))


def _click(app: AppTest, label: str) -> None:
    matches = [button for button in app.button if button.label == label]
    assert matches, (label, [button.label for button in app.button])
    matches[0].click().run()
    assert not app.exception


def _assert_no_live_buttons(app: AppTest) -> None:
    forbidden = re.compile(r"\b(send|post|schedule|sync to crm)\b", re.IGNORECASE)
    assert not [button.label for button in app.button if forbidden.search(button.label)]


def _machine_snapshot(app: AppTest):
    return deepcopy(
        {
            "journey_stage": app.session_state["journey_stage"],
            "qualification": app.session_state["qualification"],
            "drafts": app.session_state["drafts"],
            "risk_review": app.session_state["risk_review"],
            "policy_decision": app.session_state["policy_decision"],
            "policy_authorized": app.session_state["policy_authorized"],
            "automation_completed": app.session_state["automation_completed"],
            "mock_actions": app.session_state["mock_actions"],
            "audit_events": app.session_state["audit_events"],
            "audit_export": app.session_state["audit_export"],
        }
    )


def test_default_is_complete_simplified_chinese_ui() -> None:
    app = AppTest.from_file(str(APP_PATH), default_timeout=30).run()
    assert not app.exception
    assert app.radio[0].label == "语言 / Language"
    assert app.radio[0].value == "中文"

    rendered = _rendered(app)
    for text in (
        "从第一个信号，到安全的下一步。",
        "每日定向找客户自动化",
        "CRM自动营销",
        "10 模块地图",
        "4 条参考旅程",
        "交互旅程",
        "正常项自动生成本地模拟结果",
        "退订、缺少同意和重复直接阻断",
        "系统性风险整批故障关闭",
        "仅证据不足或记录级策略异常转人工接管",
        "合成演示允许",
        "绝不授权真实联系",
    ):
        assert text in rendered
    for leaked in (
        "From first signal to safe next step.",
        "Automated daily prospecting",
        "Policy-gated CRM marketing automation",
        "Synthetic daily workbench",
    ):
        assert leaked not in rendered

    assert rendered.count('class="workbench-card ') == 2
    assert rendered.count('class="module-card"') == 10
    assert rendered.count('class="workflow-card"') == 4
    assert rendered.count('class="step ') == 7
    assert [button.label for button in app.button] == [
        "运行完整合成自动化",
        "重置合成旅程",
    ]
    _assert_no_live_buttons(app)


def test_switch_to_complete_english_ui_without_chinese_mix() -> None:
    app = AppTest.from_file(str(APP_PATH), default_timeout=30).run()
    app.radio[0].set_value("English").run()
    assert not app.exception

    rendered = _rendered(app)
    for text in (
        "From first signal to safe next step.",
        "Automated daily prospecting",
        "Policy-gated CRM marketing automation",
        "10-module map",
        "4 reference journeys",
        "Interactive journey",
        "Normal items continue to local Mock outputs",
        "unsubscribe, missing consent, and duplicates are blocked",
        "systemic risk fails the batch closed",
        "only insufficient evidence or a record-level policy exception goes to manual handoff",
        "synthetic demo allowed",
        "never authorizes real contact",
    ):
        assert text in rendered
    for leaked in (
        "从第一个信号，到安全的下一步。",
        "每日定向找客户自动化",
        "CRM自动营销",
        "合成日工作台",
    ):
        assert leaked not in rendered
    assert [button.label for button in app.button] == [
        "Run full synthetic automation",
        "Reset synthetic journey",
    ]
    _assert_no_live_buttons(app)


@pytest.mark.parametrize(
    (
        "language",
        "button",
        "complete_text",
        "audit_text",
        "download_label",
        "expander_label",
        "tab_labels",
    ),
    [
        (
            "中文",
            "运行完整合成自动化",
            "合成自动化已完成",
            "策略允许模拟执行",
            "下载合成审计 JSON",
            "查看完整旅程详情",
            ["线索", "判断", "草稿", "风险", "策略门禁"],
        ),
        (
            "English",
            "Run full synthetic automation",
            "Synthetic automation complete",
            "Policy-authorized Mock",
            "Download synthetic audit JSON",
            "Review complete journey details",
            ["Lead", "Qualification", "Drafts", "Risk", "Policy gate"],
        ),
    ],
)
def test_one_click_full_flow_is_fully_localized(
    language,
    button,
    complete_text,
    audit_text,
    download_label,
    expander_label,
    tab_labels,
) -> None:
    app = AppTest.from_file(str(APP_PATH), default_timeout=30).run()
    if language == "English":
        app.radio[0].set_value(language).run()
    _click(app, button)

    assert complete_text in _rendered(app)
    assert audit_text in _rendered(app)
    assert [item.label for item in app.get("download_button")] == [download_label]
    assert app.expander[0].label == expander_label
    assert [tab.label for tab in app.tabs] == tab_labels
    assert len(app.json) == 3
    assert app.session_state["audit_finalized"] is True
    assert app.session_state["policy_decision"]["decision"] == "policy_authorized_mock"
    assert app.session_state["policy_decision"]["contact_permission"] == (
        "synthetic_demo_allowed"
    )
    assert app.session_state["policy_decision"]["permission_scope"] == "local_mock_only"
    assert len(app.session_state["audit_events"]) == 9
    assert all(event["external_effect"] == "none" for event in app.session_state["audit_events"])
    _assert_no_live_buttons(app)


def test_language_switch_does_not_mutate_machine_state_or_audit() -> None:
    app = AppTest.from_file(str(APP_PATH), default_timeout=30).run()
    _click(app, "运行完整合成自动化")
    chinese_snapshot = _machine_snapshot(app)
    chinese_export = json.dumps(chinese_snapshot["audit_export"], sort_keys=True)

    app.radio[0].set_value("English").run()
    assert not app.exception
    assert _machine_snapshot(app) == chinese_snapshot
    assert json.dumps(app.session_state["audit_export"], sort_keys=True) == chinese_export


def test_audit_schema_and_enums_are_locale_independent() -> None:
    exports = []
    for language, button in (
        ("中文", "运行完整合成自动化"),
        ("English", "Run full synthetic automation"),
    ):
        app = AppTest.from_file(str(APP_PATH), default_timeout=30).run()
        if language == "English":
            app.radio[0].set_value(language).run()
        _click(app, button)
        exports.append(deepcopy(app.session_state["audit_export"]))

    assert exports[0] == exports[1]
    export = exports[0]
    assert export["schema_kind"] == "synthetic_ui_audit"
    assert export["schema_version"] == "1.1"
    assert export["decision"] == "policy_authorized"
    assert export["execution_mode"] == "mock_only"
    assert export["contact_permission"] == "synthetic_demo_allowed"
    assert export["contact_permission_scope"] == "local_mock_only"
    assert export["external_effects"] == "none"
    assert export["live_send_enabled"] is False
    assert export["human_handoff_required"] is False
    assert all(event["stage"].isascii() for event in export["events"])
    assert all(event["decision"].isascii() for event in export["events"])
