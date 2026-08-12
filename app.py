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
    ("Content Studio", "内容工作室", "Shape useful, evidence-led stories.", "✦", "Create"),
    ("Community Radar", "社区雷达", "Notice relevant themes and conversations.", "◉", "Discover"),
    ("Prospect Hunter", "潜客发现", "Turn fit signals into reviewable prospects.", "⌖", "Discover"),
    ("Lead Intake", "线索入库", "Capture context without losing the source.", "↳", "Core"),
    ("Social Inbox", "社媒收件箱", "Triage replies and prepare response options.", "◎", "Engage"),
    ("Outreach Copilot", "触达助手", "Draft careful email and social outreach.", "➤", "Engage"),
    ("CRM Follow-up", "CRM跟进", "Propose the next step and keep it visible.", "◇", "Operate"),
    ("Conversation Desk", "对话工作台", "Bring context and reply drafts together.", "◫", "Operate"),
    ("Insight Engine", "洞察引擎", "Learn from outcomes, gaps, and questions.", "∿", "Learn"),
    ("Commerce Ops Lab", "电商运营实验室", "Explore isolated commerce draft payloads.", "⚗", "Lab"),
]

WORKFLOWS = [
    (
        "01",
        "Find the right conversation",
        "发现合适的对话",
        "Community Radar → Prospect Hunter → Lead Intake",
        "Turn a signal into a sourced, reviewable lead.",
    ),
    (
        "02",
        "Engage with care",
        "谨慎触达",
        "Content Studio → Outreach Copilot → Social Inbox",
        "Prepare useful drafts without crossing into sending.",
    ),
    (
        "03",
        "Move work forward",
        "推进跟进",
        "CRM Follow-up → Conversation Desk",
        "Keep ownership, context, and approval together.",
    ),
    (
        "04",
        "Learn and experiment",
        "复盘与实验",
        "Insight Engine → Commerce Ops Lab",
        "Learn from a safe audit trail; isolate lab payloads.",
    ),
]

JOURNEY = [
    ("Lead intake", "线索入库"),
    ("Qualification", "线索判断"),
    ("Draft", "生成草稿"),
    ("Privacy & risk", "隐私与风险"),
    ("Human approval", "人工批准"),
    ("Mock workspaces", "模拟工作区"),
    ("Audit", "审计记录"),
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
        "contact_permission": "unknown",
        "sensitive_data": False,
    },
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


def initialize_demo() -> None:
    defaults = {
        "journey_stage": 0,
        "qualification": {},
        "drafts": {},
        "risk_review": {},
        "approved": False,
        "mock_actions": [],
        "audit_events": [],
        "audit_finalized": False,
        "human_review_confirmed": False,
        "mock_crm": True,
        "mock_email": True,
        "mock_social": True,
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


def reset_demo() -> None:
    keys = [
        "journey_stage",
        "qualification",
        "drafts",
        "risk_review",
        "approved",
        "mock_actions",
        "audit_events",
        "audit_finalized",
        "human_review_confirmed",
        "mock_crm",
        "mock_email",
        "mock_social",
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
core_available = detect_workflow_engine()


with st.sidebar:
    st.markdown("### ✦ Sales Copilot")
    st.caption("A guided, synthetic product tour")
    st.divider()
    st.markdown("**This workspace is safe by design**")
    st.caption("Every name and organization is fictional. Nothing leaves this app.")
    st.markdown("**Today’s journey**")
    st.caption("Capture → qualify → draft → review → approve → preview → audit")
    st.divider()
    engine_text = "Repository workflow ready" if core_available else "Portable demo mode"
    st.markdown("🟢 **{}**".format(engine_text))
    st.caption("Both modes keep external effects disabled.")
    if st.button("Reset guided journey", use_container_width=True):
        reset_demo()
        rerun()


st.markdown(
    """
    <section class="hero">
      <div class="hero-kicker">Open · Offline-first · Human-approved</div>
      <h1>From first signal to safe next step.</h1>
      <p>A calm workspace for export-sales teams to capture context, shape useful drafts,
      review risk, and decide what happens next — with people firmly in control.</p>
      <div class="hero-pills">
        <span class="hero-pill">10-module product map</span>
        <span class="hero-pill">4 reference journeys</span>
        <span class="hero-pill">1 interactive journey</span>
        <span class="hero-pill">0 live sends in this demo</span>
      </div>
    </section>
    <div class="safety-ribbon">
      <span><span class="status-dot"></span><strong>Synthetic sandbox</strong> · CRM, email, social, and commerce remain local previews.</span>
      <span>审阅后再行动</span>
    </div>
    """,
    unsafe_allow_html=True,
)


st.markdown(
    """
    <div class="section-head">
      <div><div class="eyebrow">Platform panorama</div><h2>One context, many careful moves</h2></div>
      <p>Signals flow through a shared evidence and approval layer. The result is a proposed action and a clear record — never a hidden send.</p>
    </div>
    <div class="panorama">
      <div class="pano-panel">
        <div class="pano-label">Listen</div><strong>Signals & conversations</strong>
        <span>Community themes · prospect notes · inbox context</span>
      </div>
      <div class="pano-arrow">→</div>
      <div class="pano-panel core">
        <div class="pano-label">Decide</div><strong>Shared guardrail core</strong>
        <span>Source evidence · qualification gaps · privacy review · human approval</span>
      </div>
      <div class="pano-arrow">→</div>
      <div class="pano-panel">
        <div class="pano-label">Prepare</div><strong>Reviewable workspaces</strong>
        <span>CRM preview · email draft · social draft · audit trail</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)


st.markdown(
    """
    <div class="section-head">
      <div><div class="eyebrow">10-module map</div><h2>A product map with explicit status</h2></div>
      <p>Nine Python modules and one isolated commerce lab share the same intent: keep evidence visible and decisions reviewable.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

for row_start in range(0, len(MODULES), 5):
    columns = st.columns(5)
    for column, module in zip(columns, MODULES[row_start : row_start + 5]):
        name, chinese, description, icon, tag = module
        with column:
            st.markdown(
                """
                <div class="module-card">
                  <div class="module-top"><span class="module-icon">{icon}</span><span class="module-tag">{tag}</span></div>
                  <h3>{name}</h3><div class="module-cn">{chinese}</div><p>{description}</p>
                </div>
                """.format(
                    icon=e(icon), tag=e(tag), name=e(name), chinese=e(chinese), description=e(description)
                ),
                unsafe_allow_html=True,
            )


st.markdown(
    """
    <div class="section-head">
      <div><div class="eyebrow">4 reference journeys</div><h2>Follow the work, not the tool</h2></div>
      <p>Four documented paths connect discovery, engagement, follow-up, and learning. The guided demo below implements one interactive journey.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

workflow_columns = st.columns(4)
for column, workflow in zip(workflow_columns, WORKFLOWS):
    number, title, chinese, path, description = workflow
    with column:
        st.markdown(
            """
            <div class="workflow-card">
              <div class="workflow-no">FLOW {number}</div><h3>{title}</h3><div class="workflow-cn">{chinese}</div>
              <div class="workflow-path">{path}</div><p>{description}</p>
            </div>
            """.format(
                number=e(number), title=e(title), chinese=e(chinese), path=e(path), description=e(description)
            ),
            unsafe_allow_html=True,
        )


st.markdown(
    """
    <div class="section-head">
      <div><div class="eyebrow">Interactive journey</div><h2>Try the approval-first flow</h2></div>
      <p>Move one fictional lead from intake to an audit-ready set of previews. Each choice stays in this browser session.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

steps_markup = []
for index, (stage_name, stage_chinese) in enumerate(JOURNEY):
    status = stage_status(index)
    marker = "✓" if status == "done" else "{:02d}".format(index + 1)
    steps_markup.append(
        '<div class="step {status}"><div class="step-no">{marker}</div>'
        '<span class="step-name">{name}</span><span class="step-cn">{chinese}</span></div>'.format(
            status=e(status), marker=e(marker), name=e(stage_name), chinese=e(stage_chinese)
        )
    )

st.markdown(
    '<div class="journey-shell"><div class="stepper">{}</div></div>'.format("".join(steps_markup)),
    unsafe_allow_html=True,
)

current_stage = int(st.session_state.journey_stage)
st.caption("Demo data only · no network connection · no live CRM update · no email send · no social post")


if current_stage == 0:
    left, right = st.columns([1.18, 0.82])
    with left:
        st.markdown(
            """
            <div class="detail-card">
              <div class="detail-label">Synthetic lead note</div>
              <h3>{company}</h3>
              <p><strong>{person}</strong> · {role}</p>
              <p>{summary}</p>
              <div class="tag-row">
                <span class="tag">{email}</span><span class="tag">{phone}</span><span class="tag">{region}</span>
              </div>
            </div>
            """.format(
                company=e(lead["company"]["name"]),
                person=e(lead["contact"]["name"]),
                role=e(lead["contact"]["role"]),
                summary=e(lead["source"]["summary"]),
                email=e(lead["contact"]["email"]),
                phone=e(lead["contact"]["phone"]),
                region=e(lead["company"]["region"]),
            ),
            unsafe_allow_html=True,
        )
    with right:
        st.info(
            "The intake keeps the source note beside the normalized fields. Contact permission remains unknown instead of being guessed."
        )
        if st.button("Capture synthetic lead", type="primary", use_container_width=True):
            record_event(
                "Lead intake",
                "captured",
                "Synthetic source and normalized fields retained together.",
            )
            st.session_state.journey_stage = 1
            rerun()


elif current_stage == 1:
    left, right = st.columns([1.18, 0.82])
    with left:
        st.markdown(
            """
            <div class="detail-card">
              <div class="detail-label">What we can support</div><h3>Promising context, important unknowns</h3>
              <p><strong>Evidence:</strong> a product category, an illustrative trial volume, and a future planning window appear in the source.</p>
              <p><strong>Still unknown:</strong> application details, decision process, approved contact channel, and delivery constraints.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        signal_columns = st.columns(3)
        signal_columns[0].metric("Supported signals", "3")
        signal_columns[1].metric("Open questions", "4")
        signal_columns[2].metric("Suggested posture", "Explore")
    with right:
        st.info("Qualification is a reasoned suggestion, not an automatic score or promise.")
        if st.button("Prepare qualification", type="primary", use_container_width=True):
            st.session_state.qualification = {
                "posture": "Explore",
                "supported_signals": [
                    "General category interest",
                    "Illustrative trial volume",
                    "Future planning window",
                ],
                "unknowns": [
                    "Application requirements",
                    "Decision process",
                    "Approved contact channel",
                    "Delivery constraints",
                ],
                "next_step": "Offer a short, low-pressure discovery conversation.",
            }
            record_event(
                "Qualification",
                "prepared",
                "Evidence and unknowns separated; posture set to Explore.",
            )
            st.session_state.journey_stage = 2
            rerun()


elif current_stage == 2:
    st.markdown(
        """
        <div class="detail-card">
          <div class="detail-label">Draft brief</div><h3>Useful, specific, and easy to decline</h3>
          <p>The copy may reference the fictional request, but it cannot claim fit, permission, delivery feasibility, or a guaranteed outcome.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if not st.session_state.drafts:
        if st.button("Create email and social drafts", type="primary", use_container_width=True):
            st.session_state.drafts = {
                "email_subject": "A brief question about your packaging exploration",
                "email_body": (
                    "Hi Morgan,\n\n"
                    "Thanks for the interest noted in our fictional event exercise. "
                    "I understand you are exploring reusable transit packaging and may begin with a small trial.\n\n"
                    "If it would be useful, we can prepare a general overview and use a short conversation "
                    "to understand the application and delivery constraints. No problem if the timing is not right.\n\n"
                    "Best,\nAlex\n\nDRAFT — NOT SENT"
                ),
                "social_body": (
                    "Hi Morgan — I saw the fictional note about exploring reusable transit packaging. "
                    "Would a short, general overview be useful? Happy to leave it there if now is not a good time. "
                    "DRAFT — NOT POSTED"
                ),
            }
            record_event(
                "Draft",
                "created",
                "Email and social variants created from supported facts only.",
            )
            rerun()
    else:
        drafts = st.session_state.drafts
        email_column, social_column = st.columns(2)
        with email_column:
            st.markdown("**Email preview · DRAFT — NOT SENT**")
            st.text_input("Subject", drafts["email_subject"], disabled=True)
            st.text_area("Body", drafts["email_body"], height=260, disabled=True)
        with social_column:
            st.markdown("**Social preview · DRAFT — NOT POSTED**")
            st.text_area("Message", drafts["social_body"], height=180, disabled=True)
            st.info("These are local previews. There is no recipient lookup, scheduling, or delivery connection.")
        if st.button("Continue to privacy & risk review", type="primary", use_container_width=True):
            st.session_state.journey_stage = 3
            rerun()


elif current_stage == 3:
    checks = [
        ("Synthetic identity", "Pass", "Uses example.org and a reserved 202-555-01xx number."),
        ("Sensitive attributes", "Pass", "No sensitive traits are collected or inferred."),
        ("Claim support", "Pass", "Drafts stay within the fictional source note."),
        ("Contact permission", "Review", "Permission is unknown; live contact would require a separate decision."),
        ("External effects", "Pass", "All destinations are local mock previews."),
    ]
    for title, result, explanation in checks:
        icon = "✓" if result == "Pass" else "!"
        st.markdown(
            """
            <div class="detail-card">
              <div class="detail-label">{icon} {result}</div><h3>{title}</h3><p>{explanation}</p>
            </div>
            """.format(icon=e(icon), result=e(result), title=e(title), explanation=e(explanation)),
            unsafe_allow_html=True,
        )
    st.warning("Review item: unknown permission blocks any real outreach. It does not block a local mock preview.")
    if st.button("Record risk review", type="primary", use_container_width=True):
        st.session_state.risk_review = {
            "outcome": "mock_preview_allowed",
            "live_outreach_allowed": False,
            "review_item": "Contact permission remains unknown.",
            "checks": checks,
        }
        record_event(
            "Privacy & risk",
            "mock preview allowed",
            "Unknown contact permission preserved; live outreach remains blocked.",
        )
        st.session_state.journey_stage = 4
        rerun()


elif current_stage == 4:
    left, right = st.columns([1.15, 0.85])
    with left:
        st.markdown(
            """
            <div class="detail-card">
              <div class="detail-label">Approval manifest</div><h3>Exactly what will happen</h3>
              <p>1. Create a local CRM card preview.</p>
              <p>2. Create a local email delivery preview marked not sent.</p>
              <p>3. Create a local social response preview marked not posted.</p>
              <p>4. Append decisions to the in-memory audit trail.</p>
              <div class="tag-row"><span class="tag">No network</span><span class="tag">No live credentials</span><span class="tag">No send</span></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with right:
        st.warning("Approval applies only to this synthetic mock run. It is not permission to contact a person or update a live system.")
        st.checkbox(
            "I reviewed the source, drafts, risk item, and mock-only scope.",
            key="human_review_confirmed",
        )
        if st.button(
            "Approve mock-only run",
            type="primary",
            use_container_width=True,
            disabled=not st.session_state.human_review_confirmed,
        ):
            st.session_state.approved = True
            record_event(
                "Human approval",
                "approved mock-only run",
                "Human approved three local previews; no live action authorized.",
            )
            st.session_state.journey_stage = 5
            rerun()


elif current_stage == 5:
    st.success("Human approval recorded for local mock previews only.")
    st.markdown("#### Choose the previews to create")
    options = st.columns(3)
    with options[0]:
        st.checkbox("Mock CRM card", key="mock_crm")
        st.caption("Preview a structured lead and next step.")
    with options[1]:
        st.checkbox("Mock email envelope", key="mock_email")
        st.caption("Preview delivery metadata; keep send disabled.")
    with options[2]:
        st.checkbox("Mock social response", key="mock_social")
        st.caption("Preview a response; keep posting disabled.")

    selected_count = sum(
        bool(value)
        for value in (
            st.session_state.mock_crm,
            st.session_state.mock_email,
            st.session_state.mock_social,
        )
    )
    if st.button(
        "Run {} local preview{}".format(selected_count, "" if selected_count == 1 else "s"),
        type="primary",
        use_container_width=True,
        disabled=(selected_count == 0 or not st.session_state.approved),
    ):
        actions: List[Dict[str, str]] = []
        if st.session_state.mock_crm:
            actions.append(
                {
                    "workspace": "CRM",
                    "result": "Preview card created",
                    "delivery": "not connected",
                }
            )
        if st.session_state.mock_email:
            actions.append(
                {
                    "workspace": "Email",
                    "result": "Envelope preview created",
                    "delivery": "not sent",
                }
            )
        if st.session_state.mock_social:
            actions.append(
                {
                    "workspace": "Social",
                    "result": "Response preview created",
                    "delivery": "not posted",
                }
            )
        st.session_state.mock_actions = actions
        for action in actions:
            record_event(
                "Mock {}".format(action["workspace"]),
                action["result"],
                "External delivery: {}.".format(action["delivery"]),
            )
        st.session_state.journey_stage = 6
        rerun()


else:
    st.markdown("#### Mock workspace results")
    action_columns = st.columns(max(len(st.session_state.mock_actions), 1))
    for column, action in zip(action_columns, st.session_state.mock_actions):
        with column:
            st.markdown(
                """
                <div class="detail-card">
                  <div class="detail-label">{workspace}</div><h3>{result}</h3><p>Delivery status: <strong>{delivery}</strong></p>
                </div>
                """.format(
                    workspace=e(action["workspace"]),
                    result=e(action["result"]),
                    delivery=e(action["delivery"]),
                ),
                unsafe_allow_html=True,
            )

    st.markdown("#### Decision trail")
    audit_rows = []
    for event in st.session_state.audit_events:
        audit_rows.append(
            """
            <div class="audit-row">
              <div class="audit-seq">{time}</div><div class="audit-stage">{stage}</div>
              <div><strong>{decision}</strong><br>{detail}</div>
            </div>
            """.format(
                time=e(event["demo_time"]),
                stage=e(event["stage"]),
                decision=e(event["decision"]),
                detail=e(event["detail"]),
            )
        )
    st.markdown('<div class="detail-card">{}</div>'.format("".join(audit_rows)), unsafe_allow_html=True)

    if not st.session_state.audit_finalized:
        if st.button("Complete synthetic journey", type="primary", use_container_width=True):
            record_event(
                "Audit",
                "completed",
                "Synthetic journey closed with no external effects.",
            )
            st.session_state.audit_finalized = True
            rerun()
    else:
        st.success("Journey complete. The audit confirms that no external effect occurred.")

    audit_export = {
        "fixture": "synthetic",
        "lead_reference": lead["reference"],
        "human_approved_mock_only": st.session_state.approved,
        "external_effects": "none",
        "live_send_enabled": False,
        "events": st.session_state.audit_events,
    }
    st.download_button(
        "Download synthetic audit JSON",
        data=json.dumps(audit_export, indent=2),
        file_name="synthetic-sales-copilot-audit.json",
        mime="application/json",
        use_container_width=True,
    )


if current_stage > 0:
    with st.expander("Review completed journey details"):
        summary_tabs = st.tabs(["Lead", "Qualification", "Drafts", "Risk", "Approval"])
        with summary_tabs[0]:
            st.json(lead)
        with summary_tabs[1]:
            if st.session_state.qualification:
                st.json(st.session_state.qualification)
            else:
                st.caption("Not prepared yet.")
        with summary_tabs[2]:
            if st.session_state.drafts:
                st.markdown("**Email · DRAFT — NOT SENT**")
                st.code(st.session_state.drafts["email_body"], language=None)
                st.markdown("**Social · DRAFT — NOT POSTED**")
                st.code(st.session_state.drafts["social_body"], language=None)
            else:
                st.caption("Not prepared yet.")
        with summary_tabs[3]:
            if st.session_state.risk_review:
                st.json(st.session_state.risk_review)
            else:
                st.caption("Not reviewed yet.")
        with summary_tabs[4]:
            if st.session_state.approved:
                st.success("Mock-only approval recorded.")
            else:
                st.caption("No approval recorded.")


st.markdown(
    """
    <div class="section-head">
      <div><div class="eyebrow">Safety & scope</div><h2>Clear boundaries make better work</h2></div>
      <p>The demonstration is intentionally narrow. It shows the decision journey without pretending to be a production connector.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

scope_columns = st.columns(3)
scope_cards = [
    (
        "Synthetic by default",
        "Names, organizations, requests, identifiers, email domains, and phone numbers in this tour are fictional examples.",
    ),
    (
        "Human before action",
        "The guided checkpoint explains each proposed preview. Approval is explicit, mock-only, and recorded in the local session.",
    ),
    (
        "Commerce stays in the lab",
        "The Shopify-shaped draft fixture is isolated under Commerce Ops Lab and has no link to core CRM, inbox, or social data.",
    ),
]
for column, card in zip(scope_columns, scope_cards):
    with column:
        st.markdown(
            '<div class="scope-card"><strong>{}</strong><p>{}</p></div>'.format(e(card[0]), e(card[1])),
            unsafe_allow_html=True,
        )

st.markdown(
    """
    <div class="footer">
      <span>Open Export Sales Copilot · public synthetic demonstration</span>
      <span>Draft → review → approve → mock → audit</span>
    </div>
    """,
    unsafe_allow_html=True,
)
