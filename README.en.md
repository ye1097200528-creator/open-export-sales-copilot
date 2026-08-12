<p align="center">
  <a href="README.md">简体中文</a> · <strong>English</strong>
</p>

# Open Export Sales Copilot

[![CI](https://github.com/ye1097200528-creator/open-export-sales-copilot/actions/workflows/ci.yml/badge.svg)](https://github.com/ye1097200528-creator/open-export-sales-copilot/actions/workflows/ci.yml)
![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-0f766e.svg)](LICENSE)

> For export salespeople, independent builders, and sales-operations practitioners: turn “which target accounts are worth researching today?” and “what should happen next in the CRM?” into local workflows that are **automatic by default, policy-gated, with human takeover on exceptions, resumable, and auditable**.

The public edition provides a synthetic demo that needs no account or API key and never sends a message or writes to an external system. It is not an autonomous SDR or another CRM. It demonstrates how routine safe items can flow automatically while exceptions and systemic risk stop at an explainable human-takeover boundary.

## Two core business workflows

| Workflow | Daily job | Public-edition output | Current status |
|---|---|---|---|
| **Daily target-account automation** | Automatically organize synthetic or imported company signals using a user-supplied market and general criteria; apply evidence gates, deduplication, and research grouping | Source summaries, missing context, candidate accounts, duplicate checks, and takeover items | **Runnable offline synthetic automation**; no scheduler, live-discovery connector, or automated platform interaction |
| **Policy-gated CRM marketing automation** | Automatically turn authorized leads into qualification, proposed CRM next steps, outreach drafts, and policy decisions | Local queue, policy authorization, mock CRM/email/social results, audit, and recovery state | **Complete local synthetic path runs automatically:** prepare → policy gate → mock execute → audit/resume; no live external connection |

The private workflow runs on a daily schedule; the public clean-room edition preserves the runnable offline workflow shape but includes no scheduler or background job. “CRM marketing automation” means that a synthetic queue normally passes through policy gates and enters mock execution automatically. It does not mean unattended scraping, connection requests, bulk outreach, or live CRM writes.

These workflows are more than architecture diagrams: [`DailyTargetAccountAutomation`](src/export_sales_copilot/workflows/daily_target_account_research.py) automatically runs offline evidence gates, company/domain deduplication, and research grouping; [`PolicyGatedCRMMarketingAutomation`](src/export_sales_copilot/workflows/policy_gated_crm_marketing.py) runs complete-batch preparation → automatic policy gate → mock execution → audit/recovery in one call. Routine eligible items need no per-item human approval. Missing evidence or caller-declared policy risk becomes `manual_handoff`; duplicates, suppression, or missing consent are blocked; systemic risk fails the batch closed before the first mock action. The [public workflow tests](tests/test_public_workflows.py) directly verify this behavior.

```mermaid
flowchart LR
    A[Market and general criteria] --> B[Synthetic or imported company signals]
    B --> C[Automatic evidence gate and deduplication]
    C --> D{Policy result}
    D -->|Eligible| E[Research groups and local queue]
    D -->|Exception| X[Block or human takeover]
    E --> F[Automatically prepare CRM next steps and drafts]
    F --> G{Policy gate}
    G -->|Authorize| H[Mock CRM / email / social result]
    G -->|Record exception| X
    G -->|Systemic risk| Y[Fail the batch closed]
    H --> I[Audit and resumable state]
```

The public repository contains no real prospect list, private selection rules, keywords, weights, thresholds, cadence, channel quotas, or internal messaging. Examples use synthetic input and generic fields only.

### From private workflows to a public clean-room edition

This repository is not a private project with a few fields removed. It is a **clean-room edition** in which the business problems are modeled, implemented, and tested again. Only reusable workflow shapes and safety invariants remain:

| General frontline-workflow problem | Public clean-room expression |
|---|---|
| Automated research, evidence organization, deduplication, pre-intake validation, and a first-touch queue in daily account research | Automatic evidence gates, normalization/deduplication, research grouping, and takeover states over synthetic company signals |
| Bounce alternatives, checkpoint recovery, and CRM handoff after first touch | Synthetic results, suppression/risk branches, idempotency and partial-failure recovery tests, mock CRM results, and audit events |
| Due queues, drafts, and policy controls for CRM marketing | Automatic synthetic-queue preparation, per-record policy decisions, queue-integrity checks, and internal policy authorization |
| Serial queue processing, bounce classification, locking/recovery, and CRM write-back | Ordered mock execution, synthetic message classification, state/recovery primitives, and generic mock payloads; exceptions hand off to people and no live write-back occurs |

The public edition uses synthetic data, offline automation, policy gates, human takeover on exceptions, mock adapters, and reproducible tests only. It does not copy private-repository code or reveal real volumes, quotas, timing intervals, market rules, platform IDs, company brands, or internal messaging. Exact human approval remains available as a high-risk or extension control, but it is not a per-item requirement on the two normal business paths.

### Why I built this

I’m Bella. I studied software engineering, but I did not enjoy traditional hand-coding and chose frontline export sales instead of a coding career. After graduation, I never worked professionally in software development.

In 2026, Codex helped me reconnect my technical foundations with firsthand export-sales experience. It lowered the barrier to learning again and building things myself: I do not have to master an entire technology stack before starting with a real business problem, learning as I build, and turning an idea into an automation workflow that can run, be tested, and improve over time. The business judgment behind target-account research, CRM follow-up, drafting, bounced-email handling, and exception handling comes from my frontline work; Codex helps me translate that judgment into code, tests, and documentation. Now, when I see a better way to work, I can build the prototype myself and check it with tests and explicit safety boundaries.

![Open Export Sales Copilot: input, policy decision, human takeover on exceptions, local mock result, and audit](docs/assets/hero.svg)

![Synthetic Streamlit product interface: safe workspace, platform panorama, and policy-gate core](docs/assets/demo.png)

<table>
  <tr>
    <td width="50%" valign="top">
      <strong>Default: plan only</strong><br><br>
      <code>export-sales-copilot demo</code><br><br>
      Reads synthetic input and produces a decision, risk notes, and an approval preview. Nothing is executed.
    </td>
    <td width="50%" valign="top">
      <strong>Explicit approval: mock only</strong><br><br>
      <code>export-sales-copilot demo --approve</code><br><br>
      Routes the approved plan to local mock adapters and records a simulated result and audit event. It never sends externally.
    </td>
  </tr>
</table>

The `demo` / `demo --approve` commands above teach the generic safety core; they are not CLI entry points for the two business automations. Those workflows currently run through the Python library API and tests. This README does not invent unimplemented CLI subcommands.

![Platform status: public runtime, architecture references, and future adapter candidates](docs/assets/platform-map.svg)

## What you will see

```text
Synthetic input → automatic decisions and policy gates → local mock result → audit and recovery
```

On the exception path, the workflow blocks the record, hands it to a person, or fails the batch closed for systemic risk. Exact human approval is a high-risk/extension harness in the generic safety core, not a per-item step in the normal queues.

The intended outcomes are not “more automated sending.” They are:

- previewing the recipient, action, risk, and target adapter before execution;
- allowing routine eligible items to flow automatically while exceptions move to human takeover;
- saving state so a workflow can resume without duplicating actions;
- recording policy decisions, timestamps, action summaries, and results; a high-risk extension may additionally bind human approval to the plan fingerprint and all action IDs;
- isolating platform integrations behind adapters;
- learning with synthetic data instead of customer records, cookies, tokens, or company material.

## Beginner-friendly launch

### Local graphical demo

Download or clone the repository, then:

- **macOS:** double-click `launch_demo.command` or run `./launch_demo.command`.
- **Windows:** double-click `launch_demo.bat`.

The launcher opens a local Streamlit demo. The interface **defaults to Simplified Chinese** and can switch between `中文 / English` in the sidebar without resetting workflow or audit state. Buttons, drafts, risk checks, Mock results, and the audit trail all follow the selected language.

The demo uses synthetic data and mock adapters. No API key is required. The first run normally needs internet access to download Streamlit and other demo dependencies; the app itself does not connect to business platforms.

### Command line

After installation:

```bash
export-sales-copilot demo
```

To observe the approved path in a new synthetic demo run:

```bash
export-sales-copilot demo --approve
```

`--approve` creates an approval record for the plan generated in that run, binding its `plan_hash` and every action ID. It does **not** enable real sending or reuse the previous command's plan. The built-in CLI produces local mock results only.

## Run from source

Python 3.9 or later is required.

```bash
git clone https://github.com/ye1097200528-creator/open-export-sales-copilot.git
cd open-export-sales-copilot
python -m pip install -e .
export-sales-copilot demo
```

Run the CLI without installing the project:

```bash
PYTHONPATH=src python -m export_sales_copilot.cli demo
```

Optional graphical demo:

```bash
python -m pip install -e ".[demo]"
streamlit run app.py
```

Development and tests:

```bash
python -m pip install -e ".[dev]"
pytest
```

### Dependencies

| Scenario | Required | Not required |
|---|---|---|
| No-key CLI demo | Python 3.9+ | API key, Node.js, browser automation, external account |
| Streamlit demo | Python 3.9+, optional `demo` extra, a modern browser | OpenAI API, CRM, mailbox, or social login |
| Read docs and synthetic examples | GitHub or a local file viewer | Python, network services, third-party accounts |
| Future external adapters | Not included in the public edition | Do not infer availability from an architecture diagram |

Node.js, Playwright, the OpenAI API, and external platforms are not dependencies of the no-key demo.

## Three critical harnesses

### Planning harness

```mermaid
flowchart LR
    A[Synthetic input] --> B[Normalize]
    B --> C[Policy checks]
    C --> D{Decision}
    D -->|Plan allowed| E[Action preview]
    D -->|Missing context| F[Request context]
    D -->|Blocked| G[Refuse with reason]
```

### Policy-gate harness

```mermaid
flowchart LR
    A[Complete local queue] --> B{Policy gate}
    B -->|Eligible| C[Internal policy authorization]
    B -->|Record exception| D[Block or human takeover]
    B -->|Systemic risk| E[Fail the batch closed]
    C --> F[Enter mock execution boundary]
    D --> G[Record reason]
    E --> G
```

For high-risk or future live-side-effect extensions, an exact human approval can be added outside the policy gate and bound to a specific plan and actions. It is not required per item on the normal synthetic path.

### Execution harness

```mermaid
flowchart LR
    A[Policy authorization or high-risk approval] --> B{Adapter type}
    B -->|Mock| C[Local simulated execution]
    B -->|Any live adapter| D[Public edition blocks]
    C --> E[Mock result]
    D --> F[Refusal reason]
    E --> G[Append audit event]
    F --> G
```

The built-in CLI and Streamlit paths use `MockActionAdapter` only. When used as a library, the execution boundary can also accept a custom adapter that explicitly declares `external_side_effects=False`. This is an extension contract, not a security certification of arbitrary third-party code; adapters with live or undeclared side effects are rejected.

## Ten modules

The ten modules form a product map: **nine Python code modules plus one isolated Commerce Ops Lab**. The public edition expresses them through synthetic inputs, rules, plans, mock outputs, and documented reference journeys. A module name does not imply that a platform is connected or that all ten modules run in one executable workflow.

| Module | Purpose | Public-edition expression |
|---|---|---|
| **Content Studio** | Prepare reviewable content drafts | Synthetic material, draft plans, checks |
| **Community Radar** | Identify useful public discussions | Offline examples and research plans; no crawling |
| **Prospect Hunter** | Organize public research and evidence | Synthetic organizations and evidence fields |
| **Lead Intake** | Normalize, deduplicate, and flag missing context | Local records and mock intake |
| **Social Inbox** | Classify cross-channel conversation intent | Synthetic messages; no live inbox |
| **Outreach Copilot** | Prepare reviewable outreach suggestions | Draft only; no live sending |
| **CRM Follow-up** | Clarify next action, owner, and state | Mock CRM update preview |
| **Conversation Desk** | Summarize context, risks, and open questions | Synthetic threads and handoff suggestions |
| **Insight Engine** | Turn events into reusable learning | Local events and sample reports |
| **Commerce Ops Lab** | Safely experiment with catalog and operations workflows | Isolated lab; no live storefront writes |

## Four product journeys

The four journeys describe product collaboration. Journeys 2 and 3 now have runnable offline Python workflows; journeys 1 and 4 remain primarily reference journeys. Streamlit currently provides and tests **one** complete interactive journey.

1. **Content and community preparation:** Content Studio → Community Radar → human selection → local draft package.
2. **Daily target-account automation (offline synthetic workflow implemented):** market and general criteria → synthetic/imported company signals → automatic evidence gates and deduplication → research groups/exception takeover; no scheduler or live-discovery connector.
3. **Policy-gated CRM marketing automation (local synthetic path implemented):** complete-batch preparation → automatic policy gate → mock execution → exception takeover, recovery, and audit; no live external connection.
4. **Learning and commerce experiments:** CRM Follow-up / Conversation Desk → Insight Engine → Commerce Ops Lab.

See [docs/journeys.md](docs/journeys.md) for inputs, decisions, and outputs.

## Platform landscape

The documented landscape includes ChatGPT Work, Codex, OpenAI API, LinkedIn, Google/public web, Meta Business Suite, Facebook Messenger, Instagram, Feishu Bitable CRM, Aliyun Mail SMTP/IMAP, Shopify, GitHub, Chrome, Playwright, Python, Node.js, Streamlit, Markdown/JSON, plus CSV and macOS Keychain on the roadmap.

| Business stage | Platforms and tools | Role in the workflow | Current public-edition status |
|---|---|---|---|
| Target-account research | Google/public web, LinkedIn, Chrome, Playwright | Real-work background for private daily automation; the public edition only accepts synthetic or imported signals | No scheduler, login, live crawling, automated interaction, or discovery connector |
| Decisions and normalization | Python, Community Radar, Prospect Hunter, Lead Intake | Automatically gate evidence, deduplicate, group, and isolate exceptions | `DailyTargetAccountAutomation` runs offline; no automatic discovery of real contacts |
| CRM workspace | Feishu Bitable CRM, CRM Follow-up | Candidate records, proposed next steps, and follow-up state | `PolicyGatedCRMMarketingAutomation` runs synthetic queues automatically; no live Feishu CRM write |
| Drafting and conversation | ChatGPT Work, optional OpenAI API, Outreach Copilot, Conversation Desk | Research/collaboration background and outreach-draft or reply-text generation | OpenAI provider is a library API only; ChatGPT Work is not a runtime dependency |
| Channel handoff | Aliyun Mail, Meta Business Suite, Facebook Messenger, Instagram | Target-channel context for email and social follow-up | Architecture reference only; no reading, sending, or publishing |
| Policy and audit | Streamlit, Python, GitHub | Automatic policy gates, human takeover on exceptions, local mock results, and reproducible collaboration | Runnable in the public edition; GitHub is not storage for secrets or customer data |

Mention in a diagram does not mean the public repository connects to a platform.

### A · Runnable in the public edition

- Python CLI and optional Streamlit UI;
- optional OpenAI API provider, currently exposed as a library API, using the user's own key and an explicitly configured `OPENAI_MODEL`; it uses the Responses API to generate outreach drafts or reply text, has no sending capability, and hardcodes no model name;
- Markdown documentation, JSON synthetic fixtures, and local JSON output; a CSV import-export contract remains on the roadmap;
- mock adapters, policy checks, approval records, and audit events;
- GitHub as the source, issue, and collaboration surface.

### B · Used in real workflows / architecture reference only

- ChatGPT Work and Codex;
- LinkedIn and Google/public web;
- Meta Business Suite, Facebook Messenger, Instagram;
- Feishu Bitable CRM, Aliyun Mail SMTP/IMAP, Shopify;
- Chrome, Playwright, Node.js, macOS Keychain.

The public repository includes no account automation, login state, cookies, tokens, live API calls, or network writes for these systems.

### C · Future adapter candidates

Candidates include Feishu Bitable, Aliyun Mail, Shopify, Meta inbox, macOS Keychain, and compliant browser research. They are not current capabilities or delivery promises. LinkedIn remains manual/import-first unless a compliant official integration path is explicitly implemented.

See [docs/platforms.md](docs/platforms.md) for the complete status and extension rules.

## What this project is not

| Category | Typical responsibility | This project's boundary |
|---|---|---|
| Autonomous SDR / bulk outreach | Automatically find and contact prospects | No unattended sending; the public edition never sends |
| CRM | Store contacts, opportunities, and activities | Does not replace a CRM; adds planning, policy gates, exception takeover, and audit before execution |
| General orchestrator such as n8n | Connect arbitrary systems and run workflows | Does not replace an orchestrator; offers export-sales reference journeys, policies, and evaluations |
| General approval platform | Approval infrastructure for any agent | Focuses on sales-domain privacy, suppression, duplication, commitment, and evidence risks |
| Prompt / skill collection | Reusable instructions | Demonstrates the full state → policy decision → mock execution / human takeover → audit loop |

## Safety boundaries

- The two business automations authorize eligible synthetic actions through policy gates by default; record-level exceptions are blocked or handed to people, and systemic risk fails the batch closed before the first mock action.
- The built-in CLI, Streamlit UI, and two public business workflows run mock adapters only; library extensions must explicitly declare that they have no external side effects.
- The generic safety core still supports human approval bound to a specific plan and actions for high-risk or extension scenarios; this is not a per-item requirement on the normal synthetic queues.
- No real customer, contact, message, account, internal ID, price, script, or business threshold is included.
- Never commit tokens, cookies, passwords, browser sessions, OAuth files, or `.env` files.
- No stealth scraping, platform-limit evasion, bulk sending, or consent bypass.
- Suppression, unsubscribe, insufficient evidence, and legal, contract, or price commitments should block automation or require handoff.
- Browser research must be limited to information you may lawfully access and must respect site terms, robots directives, and applicable law.
- Logs should minimize personal data and support redaction, retention, and deletion policies.

Read [RESPONSIBLE_USE.md](RESPONSIBLE_USE.md) and [SECURITY.md](SECURITY.md) before use.

## Verifiable safety evidence

The current local release check includes **70 automated tests**. The `src/export_sales_copilot` Python package has **93% statement coverage**; that coverage scope excludes `app.py`. CI verifies both languages, locale-invariant workflow state and audit exports, and the complete Streamlit automation journey on Python 3.9 and 3.12.

Tests directly prove that daily research automatically applies evidence gates and company/domain deduplication; eligible CRM items receive internal policy authorization and run against mocks, while exceptions are blocked or handed off and systemic risk or suppression fails closed before the first mock action. The generic safety core also verifies its explicit-approval boundary and invalidates approval after plan changes. Live or undeclared adapters fail closed, logs redact email addresses and phone numbers, retries stay idempotent, partial failures resume, and the complete UI journey records `external_effect=none`.

```bash
python -m pip install -e ".[dev,demo]"
pytest --cov=export_sales_copilot --cov-report=term-missing
```

## Roadmap

The roadmap describes direction, not dates or promises.

- [x] No-key synthetic demo
- [x] Two offline synthetic workflows with automatic policy gates and human takeover on exceptions
- [x] Dry-run and explicitly approved generic-safety-core mock paths
- [x] Ten-module product map, four reference journeys, and platform-boundary documentation
- [x] Reproducible safety evaluations and fail-closed tests
- [ ] Generic CSV / JSON import-export contract
- [ ] Adapter SDK and permission capability declarations
- [x] Optional OpenAI provider without changing the offline default
- [ ] Security-reviewed CRM, mail, and commerce adapter prototypes
- [x] Recovery, idempotency, and audit-export examples

## Contributing

Contributions are welcome for synthetic journeys, policies, evaluations, mock adapters, documentation, translations, accessibility improvements, and tests that prove policy gates, exception takeover, fail-closed behavior, or high-risk approval invariants.

Do not contribute customer data, company-confidential material, cookies, tokens, account exports, or implementations that may violate a third-party platform's terms. Read [CONTRIBUTING.md](CONTRIBUTING.md) first.

## Repository structure

```text
open-export-sales-copilot/
├── README.md / README.en.md       # Chinese entry point and English guide
├── app.py                         # Optional local Streamlit demo
├── src/export_sales_copilot/      # CLI, core, modules, and two offline workflows
├── skills/                        # Portable public skill examples
├── examples/synthetic/            # Fully fictional inputs and expected outputs
├── labs/commerce-ops/             # Isolated commerce-operations experiments
├── tests/                         # Safety invariants and behavior tests
├── docs/                          # Architecture, journeys, platforms, and assets
├── RESPONSIBLE_USE.md             # Responsible-use boundaries
├── SECURITY.md                    # Security reporting
└── pyproject.toml                 # Python package and optional dependencies
```

## Platform disclaimer

Open Export Sales Copilot is an independent open-source community project. It is **not affiliated with, endorsed by, sponsored by, or partnered with** OpenAI, LinkedIn, Google, Meta, Facebook, Instagram, Feishu/Lark, Alibaba Cloud/Aliyun, Shopify, GitHub, Google Chrome, Microsoft, or any other named platform. Names identify interoperability context or future adapter candidates only. All trademarks belong to their owners.

You are responsible for complying with third-party terms, API policies, privacy obligations, anti-spam rules, and applicable law.

## License

Released under the [Apache License 2.0](LICENSE). Third-party services remain governed by their own terms.
