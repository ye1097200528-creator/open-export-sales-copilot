<p align="center">
  <a href="README.md">简体中文</a> · <strong>English</strong>
</p>

# Open Export Sales Copilot

[![CI](https://github.com/ye1097200528-creator/open-export-sales-copilot/actions/workflows/ci.yml/badge.svg)](https://github.com/ye1097200528-creator/open-export-sales-copilot/actions/workflows/ci.yml)
![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-3776AB)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-0f766e.svg)](LICENSE)

> For export salespeople, independent builders, and sales-operations practitioners: turn fragmented research, lead intake, follow-up, and learning into workflows that are **previewed, human-approved, resumable, and auditable**.

The public edition provides a synthetic demo that needs no account or API key and never sends a message or writes to an external system. It is not an autonomous SDR or another CRM. It demonstrates how AI-assisted sales operations can keep people in control.

![Open Export Sales Copilot: input, decision, human approval, local mock result, and audit](docs/assets/hero.svg)

![Synthetic Streamlit product interface: safe workspace, platform panorama, and human-approval core](docs/assets/demo.png)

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

![Platform status: public runtime, architecture references, and future adapter candidates](docs/assets/platform-map.svg)

## What you will see

```text
Synthetic input → decision and policy checks → human approval → local mock result → audit record
```

The intended outcomes are not “more automated sending.” They are:

- previewing the recipient, action, risk, and target adapter before execution;
- preserving an explicit human checkpoint for external side effects;
- saving state so a workflow can resume without duplicating actions;
- recording decisions, timestamps, action summaries, and results, while a separate approval record binds the plan fingerprint and all action IDs;
- isolating platform integrations behind adapters;
- learning with synthetic data instead of customer records, cookies, tokens, or company material.

## Beginner-friendly launch

### Local graphical demo

Download or clone the repository, then:

- **macOS:** double-click `launch_demo.command` or run `./launch_demo.command`.
- **Windows:** double-click `launch_demo.bat`.

The launcher opens a local Streamlit demo using synthetic data and mock adapters. No API key is required. The first run normally needs internet access to download Streamlit and other demo dependencies; the app itself does not connect to business platforms.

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

### Approval harness

```mermaid
flowchart LR
    A[Action preview] --> B{External side effect?}
    B -->|No| C[Keep as draft or plan]
    B -->|Yes| D[Human checkpoint]
    D -->|Approve| E[Record plan hash and action IDs]
    D -->|Revise| F[Return to plan]
    D -->|Deny| G[Stop and audit]
```

### Execution harness

```mermaid
flowchart LR
    A[Approval record] --> B{Adapter type}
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

## Four reference journeys

These are four documented reference journeys. Streamlit currently provides and tests **one** complete interactive journey.

1. **Content and community preparation:** Content Studio → Community Radar → human selection → local draft package.
2. **Prospect research and intake:** Prospect Hunter → Lead Intake → CRM Follow-up → mock record.
3. **Inbox and safe outreach:** Social Inbox → Conversation Desk → Outreach Copilot → approval or human handoff.
4. **Learning and commerce experiments:** CRM Follow-up / Conversation Desk → Insight Engine → Commerce Ops Lab.

See [docs/journeys.md](docs/journeys.md) for inputs, decisions, and outputs.

## Platform landscape

The documented landscape includes ChatGPT Work, Codex, OpenAI API, LinkedIn, Google/public web, Meta Business Suite, Facebook Messenger, Instagram, Feishu Bitable CRM, Aliyun Mail SMTP/IMAP, Shopify, GitHub, Chrome, Playwright, Python, Node.js, Streamlit, Markdown/JSON, plus CSV and macOS Keychain on the roadmap.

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
| CRM | Store contacts, opportunities, and activities | Does not replace a CRM; adds planning, policy, approval, and audit before execution |
| General orchestrator such as n8n | Connect arbitrary systems and run workflows | Does not replace an orchestrator; offers export-sales reference journeys, policies, and evaluations |
| General approval platform | Approval infrastructure for any agent | Focuses on sales-domain privacy, suppression, duplication, commitment, and evidence risks |
| Prompt / skill collection | Reusable instructions | Demonstrates the full state → decision → approval → mock execution → audit loop |

## Safety boundaries

- Without explicit approval, the workflow cannot enter execution.
- Even with approval, the built-in CLI and Streamlit paths run mock adapters only; library extensions must explicitly declare that they have no external side effects.
- No real customer, contact, message, account, internal ID, price, script, or business threshold is included.
- Never commit tokens, cookies, passwords, browser sessions, OAuth files, or `.env` files.
- No stealth scraping, platform-limit evasion, bulk sending, or consent bypass.
- Suppression, unsubscribe, insufficient evidence, and legal, contract, or price commitments should block automation or require handoff.
- Browser research must be limited to information you may lawfully access and must respect site terms, robots directives, and applicable law.
- Logs should minimize personal data and support redaction, retention, and deletion policies.

Read [RESPONSIBLE_USE.md](RESPONSIBLE_USE.md) and [SECURITY.md](SECURITY.md) before use.

## Verifiable safety evidence

The v0.1.0 local release check includes **45 automated tests**. The `src/export_sales_copilot` Python package has **92% statement coverage**; that coverage scope excludes `app.py`. CI reruns the core tests and one complete Streamlit interactive journey on Python 3.9 and 3.12.

Tests directly prove that unapproved execution is blocked, changed plans invalidate approval, unsubscribe blocks action, live or undeclared adapters fail closed, emails and phone numbers are redacted from logs, retries stay idempotent, partial failures can resume, and every event in the full nine-event UI journey has `external_effect=none`.

```bash
python -m pip install -e ".[dev,demo]"
pytest --cov=export_sales_copilot --cov-report=term-missing
```

## Roadmap

The roadmap describes direction, not dates or promises.

- [x] No-key synthetic demo
- [x] Dry-run and explicitly approved mock paths
- [x] Ten-module product map, four reference journeys, and platform-boundary documentation
- [x] Reproducible safety evaluations and fail-closed tests
- [ ] Generic CSV / JSON import-export contract
- [ ] Adapter SDK and permission capability declarations
- [x] Optional OpenAI provider without changing the offline default
- [ ] Security-reviewed CRM, mail, and commerce adapter prototypes
- [x] Recovery, idempotency, and audit-export examples

## Contributing

Contributions are welcome for synthetic journeys, policies, evaluations, mock adapters, documentation, translations, accessibility improvements, and tests that prove unapproved actions cannot execute.

Do not contribute customer data, company-confidential material, cookies, tokens, account exports, or implementations that may violate a third-party platform's terms. Read [CONTRIBUTING.md](CONTRIBUTING.md) first.

## Repository structure

```text
open-export-sales-copilot/
├── README.md / README.en.md       # Chinese entry point and English guide
├── app.py                         # Optional local Streamlit demo
├── src/export_sales_copilot/      # CLI, core, and modules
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
