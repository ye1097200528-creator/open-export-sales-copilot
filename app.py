"""Nontechnical, synthetic Streamlit tour for Open Export Sales Copilot.

The demo is deliberately self-contained: every displayed person, organization, and
action is fictional; network actions are represented by local previews only.
"""

import html
import json
from pathlib import Path
from typing import Any, Dict, List

import streamlit as st

st.set_page_config(
    page_title="Open Export Sales Copilot",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)


ROOT = Path(__file__).resolve().parent

MODULES = [
    {
        "en": "Content Studio", "zh": "内容工作室", "icon": "✦", "tag_en": "Create",
        "tag_zh": "创作", "description_en": "Shape useful, evidence-led stories.",
        "description_zh": "把证据整理成有用、可审阅的内容。",
    },
    {
        "en": "Community Radar", "zh": "社区雷达", "icon": "◉", "tag_en": "Discover",
        "tag_zh": "发现", "description_en": "Notice relevant themes and conversations.",
        "description_zh": "识别值得关注的主题与对话。",
    },
    {
        "en": "Prospect Hunter", "zh": "潜客发现", "icon": "⌖", "tag_en": "Discover",
        "tag_zh": "发现", "description_en": "Turn fit signals into reviewable prospects.",
        "description_zh": "把匹配信号整理成可检查的潜客。",
    },
    {
        "en": "Lead Intake", "zh": "线索入库", "icon": "↳", "tag_en": "Core",
        "tag_zh": "核心", "description_en": "Capture context without losing the source.",
        "description_zh": "保留来源，同时结构化线索背景。",
    },
    {
        "en": "Social Inbox", "zh": "社媒收件箱", "icon": "◎", "tag_en": "Engage",
        "tag_zh": "互动", "description_en": "Triage replies and prepare response options.",
        "description_zh": "整理回复，并准备回应选项。",
    },
    {
        "en": "Outreach Copilot", "zh": "触达助手", "icon": "➤", "tag_en": "Engage",
        "tag_zh": "互动", "description_en": "Draft careful email and social outreach.",
        "description_zh": "准备谨慎的邮件与社媒草稿。",
    },
    {
        "en": "CRM Follow-up", "zh": "CRM跟进", "icon": "◇", "tag_en": "Operate",
        "tag_zh": "运营", "description_en": "Propose the next step and keep it visible.",
        "description_zh": "建议下一步，并让跟进状态清晰可见。",
    },
    {
        "en": "Conversation Desk", "zh": "对话工作台", "icon": "◫", "tag_en": "Operate",
        "tag_zh": "运营", "description_en": "Bring context and reply drafts together.",
        "description_zh": "集中呈现背景与回复草稿。",
    },
    {
        "en": "Insight Engine", "zh": "洞察引擎", "icon": "∿", "tag_en": "Learn",
        "tag_zh": "学习", "description_en": "Learn from outcomes, gaps, and questions.",
        "description_zh": "从结果、缺口和问题中学习。",
    },
    {
        "en": "Commerce Ops Lab", "zh": "电商运营实验室", "icon": "⚗", "tag_en": "Lab",
        "tag_zh": "实验", "description_en": "Explore isolated commerce draft payloads.",
        "description_zh": "在隔离环境中探索电商草稿载荷。",
    },
]

WORKFLOWS = [
    {
        "number": "01", "en": "Automated daily prospecting", "zh": "每日定向找客户自动化",
        "path_en": "Community Radar → Prospect Hunter → Lead Intake",
        "path_zh": "社区雷达 → 潜客发现 → 线索入库",
        "description_en": "One synthetic start runs research to mock intake; policy pauses exceptions.",
        "description_zh": "一次启动完成合成研究到模拟入库；异常由策略暂停。",
    },
    {
        "number": "02", "en": "Policy-gated CRM marketing automation", "zh": "CRM自动营销",
        "path_en": "Content Studio → Outreach Copilot → CRM Follow-up",
        "path_zh": "内容工作室 → 触达助手 → CRM跟进",
        "description_en": "One synthetic start prepares plans, drafts, and mock outputs through policy.",
        "description_zh": "一次启动，通过策略自动准备计划、草稿与模拟结果。",
    },
    {
        "number": "03", "en": "Move work forward", "zh": "推进跟进",
        "path_en": "CRM Follow-up → Conversation Desk", "path_zh": "CRM跟进 → 对话工作台",
        "description_en": "Keep ownership, context, policy decisions, and exception handoffs together.",
        "description_zh": "集中呈现负责人、背景、策略决定与异常交接。",
    },
    {
        "number": "04", "en": "Learn and experiment", "zh": "复盘与实验",
        "path_en": "Insight Engine → Commerce Ops Lab", "path_zh": "洞察引擎 → 电商运营实验室",
        "description_en": "Learn from a safe audit trail; isolate lab payloads.",
        "description_zh": "从安全审计轨迹中学习，并隔离实验载荷。",
    },
]

JOURNEY = [
    {"en": "Lead intake", "zh": "线索入库"},
    {"en": "Qualification", "zh": "线索判断"},
    {"en": "Draft", "zh": "生成草稿"},
    {"en": "Privacy & risk", "zh": "隐私与风险"},
    {"en": "Policy gate", "zh": "策略门禁"},
    {"en": "Mock workspaces", "zh": "模拟工作区"},
    {"en": "Audit", "zh": "审计记录"},
]


FALLBACK_LEAD = {
    "fixture_notice": "Entirely synthetic training data.",
    "lead": {
        "reference": "SYN-LEAD-001",
        "company": {
            "name": "Example Works Cooperative",
            "website": "https://example.org",
            "region": "Demo Region",
        },
        "contact": {
            "name": "Morgan Lee",
            "role": "Procurement Coordinator",
            "email": "morgan.lee@example.org",
            "phone": "+1-202-555-0142",
        },
        "source": {
            "channel": "synthetic event note",
            "summary": "Asked for a general introduction to reusable transit packaging during a fictional training exercise.",
        },
        "request": {
            "need": "Explore reusable transit packaging for a training scenario.",
            "volume": "Illustrative trial of 120 units.",
            "timing": "A future planning cycle.",
            "destination": "Demo Region",
        },
        "contact_permission": "synthetic_demo_allowed",
        "contact_permission_scope": "local_mock_only",
        "sensitive_data": False,
    },
}

FALLBACK_DAILY_WORKBENCH = {
    "fixture_notice": "Entirely synthetic daily-workbench preview.",
    "preview_day": "Illustrative day 01",
    "preview_day_zh": "演示日 01",
    "external_switches": {
        "network_enabled": False,
        "crawler_enabled": False,
        "contact_enabled": False,
        "scheduler_enabled": False,
        "timer_enabled": False,
        "send_enabled": False,
        "post_enabled": False,
        "crm_write_enabled": False,
    },
    "automation_runtime": {
        "trigger": "one_shot_synthetic_run",
        "normal_path": "Deterministic policy gate continues automatically to local mock outputs.",
        "normal_path_zh": "确定性策略门禁让正常项自动继续到本地模拟结果。",
        "exception_path": (
            "Route exceptions deterministically: unsubscribe, missing consent, or duplicates "
            "are blocked; systemic risk fails the entire batch closed; only insufficient evidence "
            "or a record-level policy exception goes to manual handoff."
        ),
        "exception_path_zh": (
            "异常按确定性规则分流：退订、缺少同意或重复记录直接阻断；系统性风险让整批"
            "故障关闭；只有证据不足或记录级策略异常转人工接管。"
        ),
        "live_side_effects": False,
    },
    "exception_routing": [
        {
            "code": "blocked",
            "title": "Record blocked",
            "title_zh": "记录阻断",
            "triggers": ["unsubscribe_signal", "missing_consent", "duplicate_record"],
            "summary": (
                "Unsubscribe, missing consent, or a duplicate blocks that record; it does not "
                "advance and is not routed as routine manual review."
            ),
            "summary_zh": (
                "退订、缺少同意或重复会直接阻断该记录；它不会继续，也不会作为常规人工审核流转。"
            ),
        },
        {
            "code": "batch_fail_closed",
            "title": "Entire batch fail-closed",
            "title_zh": "整批故障关闭",
            "triggers": ["systemic_risk"],
            "summary": (
                "A systemic risk halts the entire batch fail-closed; no record advances to a Mock output."
            ),
            "summary_zh": "系统性风险触发整批故障关闭；所有记录停止，不生成任何模拟结果。",
        },
        {
            "code": "manual_handoff",
            "title": "Manual handoff",
            "title_zh": "人工接管",
            "triggers": ["insufficient_evidence", "record_level_policy_exception"],
            "summary": (
                "Only insufficient evidence or a record-level policy exception pauses that "
                "record for manual handoff."
            ),
            "summary_zh": "只有证据不足或记录级策略异常会暂停该记录并转人工接管。",
        },
    ],
    "workstreams": [
        {
            "id": "automated-daily-prospecting",
            "title": "Automated daily prospecting",
            "title_zh": "每日定向找客户自动化",
            "mode": "one_shot_policy_gated_automation",
            "mode_label": "One-shot automation · deterministic policy gate",
            "mode_label_zh": "一次启动 · 确定性策略门禁",
            "status": "Ready for one complete synthetic run",
            "status_zh": "可一次启动完整合成流程",
            "path": "Community Radar → Prospect Hunter → Lead Intake",
            "path_zh": "社区雷达 → 潜客发现 → 线索入库",
            "summary": "Automatically run fictional research, qualification, and shortlisting.",
            "summary_zh": "一次启动后，自动完成虚构研究、资格判断与候选清单整理。",
            "preview_items": [
                "3 synthetic organization research cards",
                "Deterministic evidence and qualification checks",
                "A policy-gated mock intake shortlist",
            ],
            "preview_items_zh": [
                "3 张合成组织研究卡",
                "确定性证据与资格检查",
                "策略门禁后的模拟入库清单",
            ],
            "boundary": "Public demo: no live crawling, contact, outreach, timer, or CRM write.",
            "boundary_zh": "公开演示：无真实抓取、联系、外联、定时器或 CRM 写入。",
        },
        {
            "id": "policy-gated-crm-marketing-automation",
            "title": "Policy-gated CRM marketing automation",
            "title_zh": "CRM自动营销",
            "mode": "one_shot_policy_gated_automation",
            "mode_label": "One-shot automation · deterministic policy gate",
            "mode_label_zh": "一次启动 · 确定性策略门禁",
            "status": "Ready for one complete synthetic run",
            "status_zh": "可一次启动完整合成流程",
            "path": "Content Studio → Outreach Copilot → CRM Follow-up",
            "path_zh": "内容工作室 → 触达助手 → CRM跟进",
            "summary": "Automatically prepare a fictional CRM plan, drafts, and mock outputs.",
            "summary_zh": "自动准备虚构 CRM 计划与草稿；正常项通过策略后生成模拟结果。",
            "preview_items": [
                "A synthetic CRM audience plan",
                "An email draft marked not sent",
                "A social draft marked not posted",
            ],
            "preview_items_zh": [
                "合成 CRM 受众计划",
                "标记为未发送的邮件草稿",
                "标记为未发布的社媒草稿",
            ],
            "boundary": "Public demo: no live contact, send, post, timer, or CRM write.",
            "boundary_zh": "公开演示：无真实联系、发送、发布、定时器或 CRM 写入。",
        },
    ],
}


def load_synthetic_lead() -> Dict[str, Any]:
    """Load the public fixture, with a local fallback for portable demos."""
    fixture = ROOT / "examples" / "synthetic" / "lead-intake.json"
    try:
        with fixture.open("r", encoding="utf-8") as source:
            payload = json.load(source)
        if isinstance(payload, dict) and isinstance(payload.get("lead"), dict):
            return payload
    except (OSError, ValueError, TypeError):
        pass
    return FALLBACK_LEAD


def load_daily_workbench() -> Dict[str, Any]:
    """Load the synthetic daily workbench without enabling external capabilities."""
    fixture = ROOT / "examples" / "synthetic" / "daily-workbench.json"
    try:
        with fixture.open("r", encoding="utf-8") as source:
            payload = json.load(source)
        switches = payload.get("external_switches", {})
        workstreams = payload.get("workstreams", [])
        if (
            isinstance(switches, dict)
            and switches
            and all(value is False for value in switches.values())
            and isinstance(workstreams, list)
            and len(workstreams) == 2
        ):
            return payload
    except (OSError, ValueError, TypeError, AttributeError):
        pass
    return FALLBACK_DAILY_WORKBENCH


def detect_workflow_engine() -> bool:
    """Detect the optional package without depending on its evolving API shape."""
    try:
        from export_sales_copilot.core.workflow import SalesCopilotWorkflow  # noqa: F401

        return True
    except Exception:
        # The product tour remains usable while the optional engine API evolves.
        return False


def rerun() -> None:
    """Support current and older Streamlit rerun names."""
    current = getattr(st, "rerun", None)
    if callable(current):
        current()
        return
    legacy = getattr(st, "experimental_rerun", None)
    if callable(legacy):
        legacy()


def e(value: Any) -> str:
    return html.escape(str(value))


def pick(locale: str, zh: str, en: str) -> str:
    return zh if locale == "zh" else en


DISPLAY_CODES = {
    "Lead intake": {"zh": "线索入库", "en": "Lead intake"},
    "Qualification": {"zh": "线索判断", "en": "Qualification"},
    "Draft": {"zh": "生成草稿", "en": "Draft"},
    "Privacy & risk": {"zh": "隐私与风险", "en": "Privacy & risk"},
    "Policy gate": {"zh": "策略门禁", "en": "Policy gate"},
    "Mock CRM": {"zh": "模拟 CRM", "en": "Mock CRM"},
    "Mock Email": {"zh": "模拟邮件", "en": "Mock Email"},
    "Mock Social": {"zh": "模拟社媒", "en": "Mock Social"},
    "Audit": {"zh": "审计记录", "en": "Audit"},
    "automatic capture": {"zh": "自动采集", "en": "Automatic capture"},
    "automatic prepare": {"zh": "自动准备", "en": "Automatic preparation"},
    "normal mock path": {"zh": "正常模拟路径", "en": "Normal Mock path"},
    "policy_authorized_mock": {"zh": "策略允许模拟执行", "en": "Policy-authorized Mock"},
    "Preview card created": {"zh": "已生成预览卡", "en": "Preview card created"},
    "Envelope preview created": {"zh": "已生成邮件信封预览", "en": "Envelope preview created"},
    "Response preview created": {"zh": "已生成回复预览", "en": "Response preview created"},
    "completed": {"zh": "已完成", "en": "Completed"},
    "not connected": {"zh": "未连接", "en": "Not connected"},
    "not sent": {"zh": "未发送", "en": "Not sent"},
    "not posted": {"zh": "未发布", "en": "Not posted"},
    "none": {"zh": "无", "en": "None"},
}

DISPLAY_DETAILS = {
    "Synthetic source normalized locally.": {
        "zh": "合成来源已在本地完成标准化。", "en": "Synthetic source normalized locally."
    },
    "Deterministic evidence checks completed.": {
        "zh": "确定性证据检查已完成。", "en": "Deterministic evidence checks completed."
    },
    "Email and social drafts prepared locally.": {
        "zh": "邮件与社媒草稿已在本地准备。", "en": "Email and social drafts prepared locally."
    },
    "No exception trigger detected.": {
        "zh": "未检测到异常触发条件。", "en": "No exception trigger detected."
    },
    "Synthetic demo permission authorized local mock outputs only; real contact remains prohibited.": {
        "zh": "合成演示权限仅允许生成本地模拟结果；真实联系仍被禁止。",
        "en": "Synthetic demo permission authorized local Mock outputs only; real contact remains prohibited.",
    },
    "One-shot synthetic automation completed locally.": {
        "zh": "一次启动的合成自动化已在本地完成。",
        "en": "One-shot synthetic automation completed locally.",
    },
    "Synthetic source and normalized fields retained together.": {
        "zh": "合成来源与标准化字段已一并保留。",
        "en": "Synthetic source and normalized fields retained together.",
    },
    "Evidence and unknowns separated; posture set to Explore.": {
        "zh": "证据与未知项已分开；建议姿态设为探索。",
        "en": "Evidence and unknowns separated; posture set to Explore.",
    },
    "Email and social variants created from supported facts only.": {
        "zh": "邮件与社媒版本仅依据已有事实生成。",
        "en": "Email and social variants created from supported facts only.",
    },
    "No anomaly, evidence failure, unsubscribe signal, or system risk detected.": {
        "zh": "未检测到异常、证据失败、退订信号或系统风险。",
        "en": "No anomaly, evidence failure, unsubscribe signal, or system risk detected.",
    },
    "Normal item automatically authorized for local Mock outputs only.": {
        "zh": "正常项已由策略自动允许，仅生成本地模拟结果。",
        "en": "Normal item automatically authorized for local Mock outputs only.",
    },
    "Synthetic journey closed with no external effects.": {
        "zh": "合成旅程已结束，没有外部影响。",
        "en": "Synthetic journey closed with no external effects.",
    },
}


def display_code(value: str, locale: str) -> str:
    return DISPLAY_CODES.get(value, {locale: value}).get(locale, value)


def display_detail(value: str, locale: str) -> str:
    if value.startswith("External delivery: "):
        delivery = value[len("External delivery: ") :].rstrip(".")
        return pick(
            locale,
            "外部交付状态：{}。".format(display_code(delivery, locale)),
            "External delivery: {}.".format(display_code(delivery, locale)),
        )
    return DISPLAY_DETAILS.get(value, {locale: value}).get(locale, value)


def initialize_demo() -> None:
    defaults = {
        "journey_stage": 0,
        "qualification": {},
        "drafts": {},
        "risk_review": {},
        "policy_decision": {},
        "policy_authorized": False,
        "automation_completed": False,
        "mock_actions": [],
        "audit_events": [],
        "audit_finalized": False,
        "audit_export": {},
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def record_event(stage: str, decision: str, detail: str) -> None:
    events = list(st.session_state.audit_events)
    sequence = len(events) + 1
    events.append(
        {
            "sequence": sequence,
            "demo_time": "T+{:02d}".format(sequence),
            "stage": stage,
            "decision": decision,
            "detail": detail,
            "external_effect": "none",
        }
    )
    st.session_state.audit_events = events


def build_audit_export() -> Dict[str, Any]:
    """Build a locale-independent, stable machine artifact."""
    return {
        "schema_kind": "synthetic_ui_audit",
        "schema_version": "1.1",
        "decision": "policy_authorized",
        "execution_mode": "mock_only",
        "fixture": "synthetic",
        "lead_reference": "SYN-LEAD-001",
        "policy_gate_decision": st.session_state.policy_decision.get("decision"),
        "contact_permission": "synthetic_demo_allowed",
        "contact_permission_scope": "local_mock_only",
        "human_handoff_required": st.session_state.policy_decision.get(
            "human_handoff_required", False
        ),
        "external_effects": "none",
        "live_send_enabled": False,
        "events": list(st.session_state.audit_events),
    }


def demo_qualification() -> Dict[str, Any]:
    return {
        "posture": "Explore",
        "contact_permission": "synthetic_demo_allowed",
        "contact_permission_scope": "local_mock_only",
        "supported_signals": [
            "General category interest",
            "Illustrative trial volume",
            "Future planning window",
        ],
        "unknowns": [
            "Application requirements",
            "Decision process",
            "Preferred channel for a hypothetical future workflow",
            "Delivery constraints",
        ],
        "next_step": "Prepare a low-pressure mock conversation preview.",
    }


def demo_drafts() -> Dict[str, str]:
    return {
        "email_subject": "A brief question about your packaging exploration",
        "email_body": (
            "Hi Morgan,\n\n"
            "Thanks for the interest noted in our fictional event exercise. "
            "I understand you are exploring reusable transit packaging and may begin "
            "with a small trial.\n\n"
            "If it would be useful, we can prepare a general overview and use a short "
            "conversation to understand the application and delivery constraints. "
            "No problem if the timing is not right.\n\n"
            "Best,\nAlex\n\nDRAFT — NOT SENT"
        ),
        "social_body": (
            "Hi Morgan — I saw the fictional note about exploring reusable transit "
            "packaging. Would a short, general overview be useful? Happy to leave it "
            "there if now is not a good time. DRAFT — NOT POSTED"
        ),
    }


def demo_risk_review() -> Dict[str, Any]:
    return {
        "outcome": "normal_mock_path",
        "live_outreach_allowed": False,
        "checks": [
            ("Synthetic identity", "Pass", "Uses reserved synthetic contact data."),
            (
                "Demo permission",
                "Pass",
                "Synthetic permission authorizes local Mock outputs only, never real contact.",
            ),
            ("Sensitive attributes", "Pass", "No sensitive traits collected or inferred."),
            ("Claim support", "Pass", "Drafts stay within the fictional source note."),
            ("External effects", "Pass", "All destinations are local mock previews."),
        ],
    }


def demo_policy_decision() -> Dict[str, Any]:
    return {
        "decision": "policy_authorized_mock",
        "normal_path": True,
        "live_action_allowed": False,
        "human_handoff_required": False,
        "contact_permission": "synthetic_demo_allowed",
        "permission_scope": "local_mock_only",
        "exception_routing": {
            "blocked": ["unsubscribe_signal", "missing_consent", "duplicate_record"],
            "batch_fail_closed": ["systemic_risk"],
            "manual_handoff": [
                "insufficient_evidence",
                "record_level_policy_exception",
            ],
        },
    }


def demo_mock_actions() -> List[Dict[str, str]]:
    return [
        {"workspace": "CRM", "result": "Preview card created", "delivery": "not connected"},
        {"workspace": "Email", "result": "Envelope preview created", "delivery": "not sent"},
        {"workspace": "Social", "result": "Response preview created", "delivery": "not posted"},
    ]


def run_one_shot_synthetic_automation() -> None:
    """Run every deterministic demo stage with no external side effects."""
    st.session_state.audit_events = []
    st.session_state.qualification = demo_qualification()
    st.session_state.drafts = demo_drafts()
    st.session_state.risk_review = demo_risk_review()
    st.session_state.policy_decision = demo_policy_decision()
    st.session_state.policy_authorized = True
    st.session_state.mock_actions = demo_mock_actions()

    record_event("Lead intake", "automatic capture", "Synthetic source normalized locally.")
    record_event("Qualification", "automatic prepare", "Deterministic evidence checks completed.")
    record_event("Draft", "automatic prepare", "Email and social drafts prepared locally.")
    record_event("Privacy & risk", "normal mock path", "No exception trigger detected.")
    record_event(
        "Policy gate",
        "policy_authorized_mock",
        "Synthetic demo permission authorized local mock outputs only; real contact remains prohibited.",
    )
    for action in st.session_state.mock_actions:
        record_event(
            "Mock {}".format(action["workspace"]),
            action["result"],
            "External delivery: {}.".format(action["delivery"]),
        )
    record_event("Audit", "completed", "One-shot synthetic automation completed locally.")

    st.session_state.journey_stage = 6
    st.session_state.audit_finalized = True
    st.session_state.automation_completed = True
    st.session_state.audit_export = build_audit_export()


def reset_demo() -> None:
    keys = [
        "journey_stage",
        "qualification",
        "drafts",
        "risk_review",
        "policy_decision",
        "policy_authorized",
        "automation_completed",
        "mock_actions",
        "audit_events",
        "audit_finalized",
        "audit_export",
    ]
    for key in keys:
        st.session_state.pop(key, None)
    initialize_demo()


def stage_status(index: int) -> str:
    current = int(st.session_state.journey_stage)
    if index < current:
        return "done"
    if index == len(JOURNEY) - 1 and st.session_state.audit_finalized:
        return "done"
    if index == current:
        return "active"
    return "queued"


st.markdown(
    """
    <style>
    :root {
        --ink: #102a35;
        --muted: #647b84;
        --mist: #f3f7f5;
        --paper: #ffffff;
        --teal: #0f766e;
        --mint: #d9f4e9;
        --lime: #cfe86b;
        --coral: #f47b67;
        --night: #092a34;
        --line: #dce9e5;
    }
    .stApp {
        color: var(--ink);
        background:
            radial-gradient(circle at 92% 2%, rgba(207,232,107,.22), transparent 23rem),
            linear-gradient(180deg, #f8fbfa 0%, #f3f7f5 46%, #ffffff 100%);
    }
    [data-testid="stSidebar"] {
        background: #092a34;
    }
    [data-testid="stSidebar"] * { color: #edf8f4; }
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] * { color: #a9c5c2; }
    [data-testid="stSidebar"] hr { border-color: rgba(255,255,255,.14); }
    [data-testid="stHeader"] { background: rgba(248,251,250,.78); }
    [data-testid="stToolbar"], [data-testid="stDecoration"],
    [data-testid="stStatusWidget"] { display: none !important; }
    [data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stStatusWidget"],
    #MainMenu, footer { display:none !important; }
    .block-container { max-width: 1280px; padding-top: 2.2rem; padding-bottom: 4rem; }
    h1, h2, h3 { color: var(--ink); letter-spacing: -.025em; }
    h1 { font-size: clamp(2.5rem, 5vw, 5rem) !important; line-height: .98 !important; }
    h2 { margin-top: 2.5rem !important; }
    .eyebrow {
        display: inline-flex; align-items: center; gap: .45rem;
        color: var(--teal); font-size: .76rem; font-weight: 800;
        letter-spacing: .12em; text-transform: uppercase; margin-bottom: .8rem;
    }
    .eyebrow:before { content: ""; width: 1.8rem; height: 2px; background: var(--lime); }
    .hero {
        overflow: hidden; position: relative; padding: 3.4rem;
        border-radius: 30px; background: var(--night); color: white;
        box-shadow: 0 24px 80px rgba(9,42,52,.18);
    }
    .hero:after {
        content: ""; position: absolute; width: 24rem; height: 24rem;
        right: -6rem; top: -9rem; border-radius: 50%;
        background: radial-gradient(circle, rgba(207,232,107,.56), rgba(15,118,110,.08) 64%, transparent 66%);
    }
    .hero-kicker { color: #cfe86b; font-weight: 800; letter-spacing: .12em; text-transform: uppercase; font-size: .74rem; }
    .hero h1 { color: white; max-width: 820px; margin: .8rem 0 1rem; position: relative; z-index: 1; }
    .hero p { color: #cfe2df; max-width: 760px; font-size: 1.12rem; line-height: 1.7; position: relative; z-index: 1; }
    .hero-pills { display:flex; gap:.55rem; flex-wrap:wrap; margin-top:1.7rem; position:relative; z-index:1; }
    .hero-pill { padding:.5rem .75rem; border:1px solid rgba(255,255,255,.18); border-radius:999px; color:#edf8f4; font-size:.78rem; background:rgba(255,255,255,.06); }
    .safety-ribbon {
        display:flex; align-items:center; justify-content:space-between; gap:1rem;
        padding:.9rem 1.1rem; margin:1rem 0 2.8rem; border:1px solid #b9ddd3;
        border-radius:14px; background:#e9f8f2; color:#235d54; font-size:.88rem;
    }
    .status-dot { display:inline-block; width:.55rem; height:.55rem; margin-right:.45rem; border-radius:50%; background:#1ea672; box-shadow:0 0 0 5px rgba(30,166,114,.12); }
    .section-head { display:flex; justify-content:space-between; align-items:end; gap:2rem; margin:3.2rem 0 1.3rem; }
    .section-head h2 { margin:0 !important; font-size:2rem; }
    .section-head p { max-width:620px; color:var(--muted); margin:0; line-height:1.6; }
    .panorama {
        display:grid; grid-template-columns:1fr auto 1.15fr auto 1fr; align-items:stretch; gap:.7rem;
        padding:1.3rem; border:1px solid var(--line); border-radius:22px; background:rgba(255,255,255,.74);
    }
    .pano-panel { padding:1.2rem; border-radius:16px; background:white; box-shadow:0 8px 24px rgba(15,55,61,.06); }
    .pano-panel.core { background:var(--night); color:white; }
    .pano-label { font-size:.7rem; font-weight:800; letter-spacing:.1em; text-transform:uppercase; color:var(--teal); }
    .pano-panel.core .pano-label { color:var(--lime); }
    .pano-panel strong { display:block; margin:.45rem 0; font-size:1.02rem; }
    .pano-panel span { display:block; color:var(--muted); font-size:.8rem; line-height:1.5; }
    .pano-panel.core span { color:#bdd3d0; }
    .pano-arrow { display:flex; align-items:center; color:#7aa69e; font-size:1.4rem; }
    .workbench-card {
        min-height:300px; padding:1.45rem; border-radius:22px; background:white;
        border:1px solid var(--line); box-shadow:0 14px 38px rgba(23,72,70,.07);
    }
    .workbench-card.prospecting { border-top:5px solid var(--lime); }
    .workbench-card.marketing { border-top:5px solid var(--coral); }
    .workbench-mode {
        display:inline-block; padding:.3rem .55rem; border-radius:999px; background:#eef8f4;
        color:var(--teal); font-size:.67rem; font-weight:850; letter-spacing:.06em; text-transform:uppercase;
    }
    .workbench-card h3 { margin:1rem 0 .2rem; font-size:1.28rem; }
    .workbench-cn { color:var(--teal); font-weight:750; font-size:.88rem; }
    .workbench-card p { color:var(--muted); font-size:.86rem; line-height:1.55; }
    .workbench-path { padding:.7rem .8rem; margin:.8rem 0; border-radius:11px; background:var(--mist); color:#315a61; font-size:.77rem; }
    .workbench-output { margin:.32rem 0; color:#3f6067; font-size:.8rem; }
    .workbench-output:before { content:"✓"; margin-right:.5rem; color:var(--teal); font-weight:900; }
    .workbench-boundary { margin-top:1rem; padding-top:.8rem; border-top:1px solid var(--line); color:#8a4b42; font-size:.76rem; font-weight:720; }
    .module-card {
        min-height:184px; padding:1.1rem; margin-bottom:1rem; border:1px solid var(--line);
        border-radius:18px; background:rgba(255,255,255,.84); box-shadow:0 10px 30px rgba(23,72,70,.055);
    }
    .module-top { display:flex; align-items:center; justify-content:space-between; }
    .module-icon { display:grid; place-items:center; width:2.15rem; height:2.15rem; border-radius:11px; background:var(--mint); color:var(--teal); font-weight:900; }
    .module-tag { color:var(--teal); background:#eef8f4; padding:.22rem .48rem; border-radius:999px; font-size:.65rem; font-weight:800; text-transform:uppercase; letter-spacing:.06em; }
    .module-card h3 { margin:1rem 0 .15rem; font-size:1.01rem; }
    .module-cn { color:#7b8e95; font-size:.77rem; font-weight:650; }
    .module-card p { color:var(--muted); font-size:.81rem; line-height:1.45; margin:.75rem 0 0; }
    .workflow-card { min-height:224px; padding:1.3rem; border-radius:20px; background:white; border:1px solid var(--line); }
    .workflow-no { color:var(--coral); font-weight:900; font-size:.78rem; letter-spacing:.08em; }
    .workflow-card h3 { font-size:1.08rem; margin:.8rem 0 .2rem; }
    .workflow-cn { color:var(--teal); font-size:.8rem; font-weight:700; }
    .workflow-path { padding:.7rem; margin:.9rem 0; border-radius:10px; background:var(--mist); color:#315a61; font-size:.76rem; line-height:1.45; }
    .workflow-card p { color:var(--muted); font-size:.82rem; line-height:1.45; }
    .journey-shell { padding:1.4rem; border-radius:24px; background:#eaf4f0; border:1px solid #d2e5df; }
    .stepper { display:grid; grid-template-columns:repeat(7,1fr); gap:.48rem; margin-bottom:1rem; }
    .step { min-height:92px; padding:.72rem; border-radius:12px; background:rgba(255,255,255,.72); border:1px solid transparent; }
    .step.done { background:#d7f0e7; color:#22685e; }
    .step.active { background:var(--night); color:white; border-color:var(--night); box-shadow:0 8px 22px rgba(9,42,52,.2); }
    .step.queued { color:#758a90; }
    .step-no { font-size:.65rem; font-weight:900; letter-spacing:.08em; opacity:.72; }
    .step-name { display:block; margin-top:.45rem; font-weight:800; font-size:.74rem; line-height:1.25; }
    .step-cn { display:block; margin-top:.22rem; font-size:.65rem; opacity:.72; }
    .detail-card { padding:1.1rem; border:1px solid var(--line); border-radius:16px; background:white; margin-bottom:.75rem; }
    .detail-label { color:var(--teal); font-weight:850; text-transform:uppercase; letter-spacing:.08em; font-size:.67rem; }
    .detail-card h3 { margin:.4rem 0 .35rem; font-size:1.12rem; }
    .detail-card p { color:var(--muted); margin:.2rem 0; font-size:.88rem; line-height:1.55; }
    .tag-row { display:flex; gap:.4rem; flex-wrap:wrap; margin:.7rem 0 0; }
    .tag { padding:.28rem .5rem; background:#f0f6f4; border-radius:7px; color:#48676c; font-size:.72rem; }
    .draft-card { padding:1.1rem; border-radius:16px; background:#f8fbfa; border-left:4px solid var(--teal); margin:.7rem 0; }
    .draft-card pre { white-space:pre-wrap; font-family:inherit; font-size:.84rem; color:#3b555b; line-height:1.55; }
    .audit-row { display:grid; grid-template-columns:4rem 8rem 1fr; gap:.7rem; padding:.72rem 0; border-bottom:1px solid var(--line); font-size:.78rem; }
    .audit-row:last-child { border-bottom:0; }
    .audit-seq { color:var(--teal); font-weight:900; }
    .audit-stage { font-weight:800; }
    .scope-card { min-height:170px; padding:1.2rem; background:var(--night); border-radius:18px; color:white; }
    .scope-card strong { display:block; color:var(--lime); margin-bottom:.65rem; }
    .scope-card p { color:#c4d9d6; font-size:.84rem; line-height:1.55; }
    .footer { margin-top:4rem; padding-top:1.2rem; border-top:1px solid var(--line); color:#789096; font-size:.78rem; display:flex; justify-content:space-between; }
    div.stButton > button { border-radius:12px; font-weight:750; min-height:2.8rem; }
    div[data-testid="stDownloadButton"] > button { border-radius:12px; font-weight:750; width:100%; }
    @media (max-width: 900px) {
        .hero { padding:2rem; }
        .panorama { grid-template-columns:1fr; }
        .pano-arrow { transform:rotate(90deg); justify-content:center; }
        .stepper { grid-template-columns:repeat(2,1fr); }
        .section-head { display:block; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


initialize_demo()
fixture = load_synthetic_lead()
lead = fixture["lead"]
daily_workbench = load_daily_workbench()
core_available = detect_workflow_engine()

with st.sidebar:
    st.markdown("### 语言 / Language")
    language_choice = st.radio(
        "语言 / Language",
        ("中文", "English"),
        horizontal=True,
        label_visibility="collapsed",
        key="language_choice",
    )

locale = "zh" if language_choice == "中文" else "en"


def tr(zh: str, en: str) -> str:
    return pick(locale, zh, en)


def localized_drafts() -> Dict[str, str]:
    if locale == "en":
        return demo_drafts()
    return {
        "email_subject": "关于包装探索的一个简短问题",
        "email_body": (
            "Morgan，你好：\n\n"
            "感谢你在本次虚构活动练习中表达兴趣。据合成记录，你正在探索可重复使用的"
            "运输包装，并可能先进行小规模试用。\n\n"
            "如果有帮助，我们可以先准备一份通用介绍，再通过简短交流了解应用场景和交付"
            "限制。如果目前时机不合适，也完全没关系。\n\n"
            "Alex\n\n草稿——未发送"
        ),
        "social_body": (
            "Morgan，你好。合成记录显示你正在探索可重复使用的运输包装。是否需要一份简短的"
            "通用介绍？如果现在不合适，也可以暂时不继续。草稿——未发布"
        ),
    }


def localized_qualification() -> Dict[str, Any]:
    if locale == "en":
        return {
            "Posture": "Explore",
            "Supported signals": demo_qualification()["supported_signals"],
            "Open questions": demo_qualification()["unknowns"],
            "Next step": demo_qualification()["next_step"],
        }
    return {
        "建议姿态": "探索",
        "联系权限": "合成演示允许",
        "权限范围": "仅限本地模拟，绝不授权真实联系",
        "已有信号": ["一般品类兴趣", "示例试用数量", "未来规划窗口"],
        "待确认问题": ["应用要求", "决策流程", "假设未来流程的偏好渠道", "交付限制"],
        "下一步": "准备一份低压力的模拟对话预览。",
    }


def localized_risk_checks() -> List[Dict[str, str]]:
    if locale == "en":
        return [
            {"Check": title, "Result": result, "Explanation": detail}
            for title, result, detail in demo_risk_review()["checks"]
        ]
    return [
        {"检查": "合成身份", "结果": "通过", "说明": "使用保留的合成联系信息。"},
        {
            "检查": "演示权限",
            "结果": "通过",
            "说明": "合成演示权限仅授权本地模拟结果，绝不授权真实联系。",
        },
        {"检查": "敏感属性", "结果": "通过", "说明": "未收集或推断敏感特征。"},
        {"检查": "主张依据", "结果": "通过", "说明": "草稿仅使用合成来源中的事实。"},
        {"检查": "外部影响", "结果": "通过", "说明": "所有目标均为本地模拟预览。"},
    ]


def localized_policy_view() -> Dict[str, Any]:
    if locale == "en":
        return {
            "Decision": "Policy-authorized Mock",
            "Normal path": "Continue automatically",
            "Contact permission": "Synthetic demo allowed",
            "Permission scope": "Local Mock only; never authorizes real contact",
            "Live action": "Disabled",
            "Human handoff": "Not required",
            "Blocked": ["Unsubscribe", "Missing consent", "Duplicate"],
            "Entire batch fail-closed": ["Systemic risk"],
            "Manual handoff only": [
                "Insufficient evidence", "Record-level policy exception"
            ],
        }
    return {
        "策略决定": "允许模拟执行",
        "正常路径": "自动继续",
        "联系权限": "合成演示允许",
        "权限范围": "仅限本地模拟，绝不授权真实联系",
        "真实动作": "已禁用",
        "人工接管": "无需接管",
        "直接阻断": ["退订", "缺少同意", "重复记录"],
        "整批故障关闭": ["系统性风险"],
        "仅人工接管": ["证据不足", "记录级策略异常"],
    }


with st.sidebar:
    st.markdown("### ✦ Sales Copilot")
    st.caption(tr("合成产品导览", "A synthetic product tour"))
    st.divider()
    st.markdown("**{}**".format(tr("安全工作区", "Safe workspace")))
    st.caption(tr("所有人物和组织均为虚构，数据不会离开本应用。", "Every person and organization is fictional. Nothing leaves this app."))
    st.markdown("**{}**".format(tr("自动化路径", "Automation path")))
    st.caption(tr("启动 → 判断 → 草稿 → 风险检查 → 策略门禁 → 模拟 → 审计", "Start → qualify → draft → risk checks → policy gate → Mock → audit"))
    st.divider()
    engine_text = tr("仓库工作流可用", "Repository workflow ready") if core_available else tr("便携演示模式", "Portable demo mode")
    st.markdown("🟢 **{}**".format(engine_text))
    st.caption(tr("两种模式均禁用外部影响。", "Both modes disable external effects."))
    if st.button(tr("重置合成旅程", "Reset synthetic journey"), use_container_width=True):
        reset_demo()
        rerun()

st.markdown(
    (
        '<section class="hero"><div class="hero-kicker">{kicker}</div>'
        '<h1>{title}</h1><p>{body}</p><div class="hero-pills">'
        '<span class="hero-pill">{pill1}</span><span class="hero-pill">{pill2}</span>'
        '<span class="hero-pill">{pill3}</span><span class="hero-pill">{pill4}</span>'
        '</div></section><div class="safety-ribbon"><span><span class="status-dot"></span>'
        '<strong>{safe}</strong> · {safe_body}</span><span>{flow}</span></div>'
    ).format(
        kicker=e(tr("开放 · 本地优先 · 策略门禁", "Open · Offline-first · Policy-gated")),
        title=e(tr("从第一个信号，到安全的下一步。", "From first signal to safe next step.")),
        body=e(tr("面向外贸销售团队的自动化工作区：整理背景、生成草稿、评估风险；正常项自动继续，不同异常按策略阻断、整批故障关闭或转人工接管。", "An automation workspace for export-sales teams: capture context, prepare drafts, evaluate risk, continue normal items automatically, and route exceptions to blocking, batch fail-closed, or manual handoff.")),
        pill1=e(tr("10 模块产品地图", "10-module product map")),
        pill2=e(tr("4 条参考旅程", "4 reference journeys")),
        pill3=e(tr("1 条交互旅程", "1 interactive journey")),
        pill4=e(tr("0 次真实发送", "0 live sends")),
        safe=e(tr("合成沙盒", "Synthetic sandbox")),
        safe_body=e(tr("CRM、邮件、社媒和电商均为本地模拟预览。", "CRM, email, social, and commerce remain local Mock previews.")),
        flow=e(tr("策略通过后自动流转", "Automatic after policy")),
    ),
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="section-head"><div><div class="eyebrow">{eyebrow}</div><h2>{title}</h2></div><p>{body}</p></div>'.format(
        eyebrow=e(tr("合成日工作台", "Synthetic daily workbench")),
        title=e(tr("两条一次启动的策略门禁自动化", "Two policy-gated, one-shot automations")),
        body=e(tr("正常项自动生成本地模拟结果；退订、缺少同意和重复直接阻断，系统性风险整批故障关闭，仅证据不足或记录级策略异常转人工接管。", "Normal items continue to local Mock outputs; unsubscribe, missing consent, and duplicates are blocked; systemic risk fails the batch closed; only insufficient evidence or a record-level policy exception goes to manual handoff.")),
    ),
    unsafe_allow_html=True,
)
st.caption(tr("合成样例驱动预览 · {} · 所有外部开关均关闭", "Fixture-driven preview · {} · all external switches are off").format(daily_workbench["preview_day_zh" if locale == "zh" else "preview_day"]))

workbench_columns = st.columns(2)
for column, workstream in zip(workbench_columns, daily_workbench["workstreams"]):
    suffix = "_zh" if locale == "zh" else ""
    card_class = "prospecting" if workstream["id"] == "automated-daily-prospecting" else "marketing"
    outputs = "".join('<div class="workbench-output">{}</div>'.format(e(item)) for item in workstream["preview_items{}".format(suffix)])
    with column:
        st.markdown(
            (
                '<div class="workbench-card {card_class}"><span class="workbench-mode">{mode}</span>'
                '<h3>{title}</h3><p><strong>{status}</strong></p><p>{summary}</p>'
                '<div class="workbench-path">{path}</div>{outputs}'
                '<div class="workbench-boundary">{boundary}</div></div>'
            ).format(
                card_class=e(card_class),
                mode=e(workstream["mode_label{}".format(suffix)]),
                title=e(workstream["title{}".format(suffix)]),
                status=e(workstream["status{}".format(suffix)]),
                summary=e(workstream["summary{}".format(suffix)]),
                path=e(workstream["path{}".format(suffix)]),
                outputs=outputs,
                boundary=e(workstream["boundary{}".format(suffix)]),
            ),
            unsafe_allow_html=True,
        )

st.markdown("#### {}".format(tr("异常分流边界", "Exception routing boundaries")))
exception_columns = st.columns(3)
for column, route in zip(exception_columns, daily_workbench["exception_routing"]):
    suffix = "_zh" if locale == "zh" else ""
    with column:
        st.markdown(
            '<div class="detail-card"><div class="detail-label">{}</div><h3>{}</h3><p>{}</p></div>'.format(
                e(route["code"]),
                e(route["title{}".format(suffix)]),
                e(route["summary{}".format(suffix)]),
            ),
            unsafe_allow_html=True,
        )

st.markdown(
    (
        '<div class="section-head"><div><div class="eyebrow">{eyebrow}</div><h2>{title}</h2></div><p>{body}</p></div>'
        '<div class="panorama"><div class="pano-panel"><div class="pano-label">{listen}</div><strong>{signals}</strong><span>{signals_body}</span></div>'
        '<div class="pano-arrow">→</div><div class="pano-panel core"><div class="pano-label">{decide}</div><strong>{core}</strong><span>{core_body}</span></div>'
        '<div class="pano-arrow">→</div><div class="pano-panel"><div class="pano-label">{prepare}</div><strong>{spaces}</strong><span>{spaces_body}</span></div></div>'
    ).format(
        eyebrow=e(tr("平台全景", "Platform panorama")), title=e(tr("一个背景，多项谨慎动作", "One context, many careful moves")),
        body=e(tr("信号进入确定性策略；正常项继续，异常项按记录阻断、整批故障关闭或人工接管留下明确结果。", "Signals enter deterministic policy; normal items continue while exceptions resolve to record blocking, batch fail-closed, or a clear manual handoff.")),
        listen=e(tr("监听", "Listen")), signals=e(tr("信号与对话", "Signals & conversations")), signals_body=e(tr("社区主题 · 潜客笔记 · 收件箱背景", "Community themes · prospect notes · inbox context")),
        decide=e(tr("判断", "Decide")), core=e(tr("共享策略核心", "Shared policy core")), core_body=e(tr("来源证据 · 资格检查 · 策略门禁 · 异常交接", "Source evidence · qualification checks · policy gate · exception handoff")),
        prepare=e(tr("准备", "Prepare")), spaces=e(tr("可审阅工作区", "Reviewable workspaces")), spaces_body=e(tr("CRM 预览 · 邮件草稿 · 社媒草稿 · 审计轨迹", "CRM preview · email draft · social draft · audit trail")),
    ),
    unsafe_allow_html=True,
)

st.markdown('<div class="section-head"><div><div class="eyebrow">{}</div><h2>{}</h2></div><p>{}</p></div>'.format(e(tr("10 模块地图", "10-module map")), e(tr("状态清晰的产品地图", "A product map with explicit status")), e(tr("九个 Python 模块和一个隔离的电商实验室，共享同一套证据与策略边界。", "Nine Python modules and one isolated commerce lab share the same evidence and policy boundaries."))), unsafe_allow_html=True)
for row_start in range(0, len(MODULES), 5):
    columns = st.columns(5)
    for column, module in zip(columns, MODULES[row_start : row_start + 5]):
        with column:
            st.markdown('<div class="module-card"><div class="module-top"><span class="module-icon">{}</span><span class="module-tag">{}</span></div><h3>{}</h3><p>{}</p></div>'.format(e(module["icon"]), e(module["tag_{}".format(locale)]), e(module[locale]), e(module["description_{}".format(locale)])), unsafe_allow_html=True)

st.markdown('<div class="section-head"><div><div class="eyebrow">{}</div><h2>{}</h2></div><p>{}</p></div>'.format(e(tr("4 条参考旅程", "4 reference journeys")), e(tr("跟随业务，而不是工具", "Follow the work, not the tool")), e(tr("四条路径连接发现、营销、跟进与学习；下方保留一条交互式合成旅程。", "Four paths connect discovery, marketing, follow-up, and learning; one synthetic journey remains interactive below."))), unsafe_allow_html=True)
workflow_columns = st.columns(4)
for column, workflow in zip(workflow_columns, WORKFLOWS):
    with column:
        st.markdown('<div class="workflow-card"><div class="workflow-no">{} {}</div><h3>{}</h3><div class="workflow-path">{}</div><p>{}</p></div>'.format(e(tr("旅程", "FLOW")), e(workflow["number"]), e(workflow[locale]), e(workflow["path_{}".format(locale)]), e(workflow["description_{}".format(locale)])), unsafe_allow_html=True)

st.markdown('<div class="section-head"><div><div class="eyebrow">{}</div><h2>{}</h2></div><p>{}</p></div>'.format(e(tr("交互旅程", "Interactive journey")), e(tr("一次运行完整的策略门禁自动化", "Run the complete policy-gated automation")), e(tr("一次启动，让虚构线索经过全部确定性阶段；正常项自动继续，不同异常按策略阻断、整批故障关闭或转人工接管。", "Start once to move a fictional lead through every deterministic stage; normal items continue automatically and exceptions are blocked, fail the batch closed, or go to manual handoff according to policy."))), unsafe_allow_html=True)
steps_markup = []
for index, stage in enumerate(JOURNEY):
    status = stage_status(index)
    marker = "✓" if status == "done" else "{:02d}".format(index + 1)
    steps_markup.append('<div class="step {}"><div class="step-no">{}</div><span class="step-name">{}</span></div>'.format(e(status), e(marker), e(stage[locale])))
st.markdown('<div class="journey-shell"><div class="stepper">{}</div></div>'.format("".join(steps_markup)), unsafe_allow_html=True)
st.caption(tr("仅使用演示数据 · 无网络 · 不写 CRM · 不发送邮件 · 不发布社媒", "Demo data only · no network · no CRM writes · no email sends · no social posts"))

if not st.session_state.automation_completed:
    left, right = st.columns([1.18, 0.82])
    with left:
        st.markdown('<div class="detail-card"><div class="detail-label">{}</div><h3>{}</h3><p><strong>{}</strong> · {}</p><p>{}</p><div class="tag-row"><span class="tag">{}</span><span class="tag">{}</span><span class="tag">{}</span></div></div>'.format(
            e(tr("合成线索记录", "Synthetic lead note")), e(tr("示例工程合作社", lead["company"]["name"])), e(tr("摩根·李", lead["contact"]["name"])), e(tr("采购协调员", lead["contact"]["role"])), e(tr("在虚构训练活动中询问可重复使用运输包装的通用介绍。", lead["source"]["summary"])), e(lead["contact"]["email"]), e(lead["contact"]["phone"]), e(tr("演示地区", lead["company"]["region"]))), unsafe_allow_html=True)
    with right:
        st.info(tr("一次启动自动完成入库、判断、草稿、风险检查、策略门禁、本地模拟结果与审计。", "One start automatically completes intake, qualification, drafts, risk checks, the policy gate, local Mock outputs, and audit."))
        st.info(tr("本线索权限为“合成演示允许”，仅授权本地模拟结果，绝不授权真实联系。", "This lead is marked synthetic demo allowed: it authorizes local Mock outputs only and never authorizes real contact."))
        st.warning(tr("退订、缺少同意或重复直接阻断；系统性风险整批故障关闭；仅证据不足或记录级策略异常转人工接管。", "Unsubscribe, missing consent, or duplicates are blocked; systemic risk fails the batch closed; only insufficient evidence or a record-level policy exception goes to manual handoff."))
        if st.button(tr("运行完整合成自动化", "Run full synthetic automation"), type="primary", use_container_width=True):
            run_one_shot_synthetic_automation()
            rerun()
else:
    st.success(tr("合成自动化已完成；策略允许本地模拟执行，未产生外部影响。", "Synthetic automation complete; policy authorized local Mock execution with no external effects."))
    st.markdown("#### {}".format(tr("模拟工作区结果", "Mock workspace results")))
    action_columns = st.columns(len(st.session_state.mock_actions))
    for column, action in zip(action_columns, st.session_state.mock_actions):
        with column:
            st.markdown('<div class="detail-card"><div class="detail-label">{}</div><h3>{}</h3><p>{}<strong>{}</strong></p></div>'.format(e(display_code("Mock {}".format(action["workspace"]), locale)), e(display_code(action["result"], locale)), e(tr("交付状态：", "Delivery status: ")), e(display_code(action["delivery"], locale))), unsafe_allow_html=True)
    st.markdown("#### {}".format(tr("策略与审计轨迹", "Policy and audit trail")))
    audit_rows = []
    for event in st.session_state.audit_events:
        audit_rows.append('<div class="audit-row"><div class="audit-seq">{}</div><div class="audit-stage">{}</div><div><strong>{}</strong><br>{}</div></div>'.format(e(event["demo_time"]), e(display_code(event["stage"], locale)), e(display_code(event["decision"], locale)), e(display_detail(event["detail"], locale))))
    st.markdown('<div class="detail-card">{}</div>'.format("".join(audit_rows)), unsafe_allow_html=True)
    st.download_button(tr("下载合成审计 JSON", "Download synthetic audit JSON"), data=json.dumps(st.session_state.audit_export, indent=2), file_name="synthetic-sales-copilot-audit.json", mime="application/json", use_container_width=True)

    with st.expander(tr("查看完整旅程详情", "Review complete journey details")):
        tabs = st.tabs([tr("线索", "Lead"), tr("判断", "Qualification"), tr("草稿", "Drafts"), tr("风险", "Risk"), tr("策略门禁", "Policy gate")])
        with tabs[0]:
            st.markdown("**{}：** {}".format(tr("组织", "Organization"), tr("示例工程合作社", lead["company"]["name"])))
            st.markdown("**{}：** {}".format(tr("联系人", "Contact"), tr("摩根·李", lead["contact"]["name"])))
            st.markdown("**{}：** {}".format(tr("需求", "Need"), tr("探索可重复使用的运输包装。", lead["request"]["need"])))
        with tabs[1]:
            st.json(localized_qualification())
        with tabs[2]:
            drafts = localized_drafts()
            st.markdown("**{}**".format(tr("邮件草稿 · 未发送", "Email draft · Not sent")))
            st.text_input(tr("主题", "Subject"), drafts["email_subject"], disabled=True)
            st.text_area(tr("正文", "Body"), drafts["email_body"], height=220, disabled=True)
            st.markdown("**{}**".format(tr("社媒草稿 · 未发布", "Social draft · Not posted")))
            st.text_area(tr("消息", "Message"), drafts["social_body"], height=130, disabled=True)
        with tabs[3]:
            st.json(localized_risk_checks())
        with tabs[4]:
            st.json(localized_policy_view())

st.markdown('<div class="section-head"><div><div class="eyebrow">{}</div><h2>{}</h2></div><p>{}</p></div>'.format(e(tr("安全与范围", "Safety & scope")), e(tr("边界清晰，自动化才可靠", "Clear boundaries make automation reliable")), e(tr("公开演示只展示机械链路与策略决定，不伪装成生产连接器。", "The public demo shows mechanical workflows and policy decisions without pretending to be a production connector."))), unsafe_allow_html=True)
scope_cards = [
    (tr("默认使用合成数据", "Synthetic by default"), tr("所有姓名、组织、请求、标识符和联系方式均为虚构示例。", "Every name, organization, request, identifier, and contact detail is fictional.")),
    (
        tr("策略先于模拟结果", "Policy before Mock output"),
        tr(
            "正常项自动继续；异常项按策略直接阻断、整批故障关闭或转人工接管；所有决定均留在本地审计中。",
            "Normal items continue automatically; policy blocks records, fails a batch closed, or requests manual handoff as appropriate; every decision is audited locally.",
        ),
    ),
    (tr("电商数据保持隔离", "Commerce remains isolated"), tr("电商草稿载荷与核心 CRM、收件箱和社媒数据完全隔离。", "Commerce draft payloads remain isolated from core CRM, inbox, and social data.")),
]
scope_columns = st.columns(3)
for column, card in zip(scope_columns, scope_cards):
    with column:
        st.markdown('<div class="scope-card"><strong>{}</strong><p>{}</p></div>'.format(e(card[0]), e(card[1])), unsafe_allow_html=True)
st.markdown('<div class="footer"><span>{}</span><span>{}</span></div>'.format(e(tr("Open Export Sales Copilot · 公开合成演示", "Open Export Sales Copilot · public synthetic demo")), e(tr("启动 → 风险检查 → 策略门禁 → 模拟 → 审计", "Start → risk checks → policy gate → Mock → audit"))), unsafe_allow_html=True)
