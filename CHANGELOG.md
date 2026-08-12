# Changelog

本项目的重要变化记录在此。版本采用 [Semantic Versioning](https://semver.org/) 思路；在 `0.x` 阶段，公共接口仍可能调整。

## [Unreleased]

### Planned

- Expand fail-closed policy and safety evaluation fixtures.
- Document the generic adapter capability contract.
- Add more fully synthetic, reproducible reference journeys.

## [0.2.1] - 2026-08-12

### Added

- Added a complete Simplified Chinese / English interface with Simplified Chinese as the default.
- Added a persistent sidebar language switch covering the product map, workflows, buttons, drafts, risk checks, policy results, Mock outputs, audit trail, detail views, and download controls.
- Added locale-invariance tests proving that switching languages does not reset workflow state or change the exported machine audit schema.
- Added explicit bilingual exception routing: suppressed, unconsented, or duplicate records are blocked; systemic risk fails the batch closed; evidence or record-level policy exceptions require manual handoff.

### Changed

- Reworked UI audit events as stable canonical machine values that are localized only when displayed.
- Versioned the synthetic UI audit export as `synthetic_ui_audit` schema `1.1`, with `policy_authorized` and `mock_only` expressed separately.
- Limited the normal synthetic fixture permission to local Mock output only; it never authorizes real contact.
- Expanded the local release check to 70 automated tests; package statement coverage remains 93% and excludes `app.py`.

## [0.2.0] - 2026-08-12

### Added

- Added `DailyTargetAccountAutomation`, a runnable offline workflow that automatically applies evidence gates, company/domain deduplication, and research grouping to synthetic or caller-supplied candidates. It includes no scheduler, live discovery connector, or platform interaction.
- Added `PolicyGatedCRMMarketingAutomation`, a runnable local synthetic path for automatic prepare → policy gate → Mock execute → audit/resume. Eligible records require no per-item human approval; record exceptions are blocked or handed off, and systemic risk fails the batch closed before the first mock action.
- Expanded the local release check to 67 automated tests and 93% statement coverage for the `src/export_sales_copilot` package; the coverage scope excludes `app.py`.

### Changed

- Reframed the public documentation around two explicit business workflows that are automatic by default, policy-gated, with human takeover on exceptions: daily target-account automation and policy-gated CRM marketing automation.
- Added a stage-by-stage platform map that distinguishes runnable local tools, real-work architecture context, and future external adapters.
- Added Bella's origin story: a software-engineering graduate who chose frontline export sales rather than a development career, and later used Codex to reconnect technical foundations with firsthand business workflows.
- Clarified that Codex assists implementation and learning while the business problems and judgment come from frontline export-sales experience; the project is not presented as having been generated automatically without Bella's work.
- Documented how private automated frontline workflows were re-modeled as a public clean-room edition using synthetic data, offline automation, policy gates, exception takeover, mocks, and tests rather than copied private code or operational parameters.
- Clarified that exact human approval remains a generic high-risk/extension control and is not a per-item step in the normal business workflows.

## [0.1.0] - 2026-08-12

### Added

- Chinese-first README and separate English README.
- No-key synthetic CLI demo contract with default Dry Run behavior.
- Explicit `--approve` path constrained to local Mock Adapters.
- Optional local Streamlit demo launch paths for macOS and Windows.
- Optional OpenAI provider library boundary for outreach-draft and reply-text generation only; it has no external sending capability.
- Ten-module product map comprising nine Python code modules and one isolated lab:
  - Content Studio
  - Community Radar
  - Prospect Hunter
  - Lead Intake
  - Social Inbox
  - Outreach Copilot
  - CRM Follow-up
  - Conversation Desk
  - Insight Engine
  - Commerce Ops Lab
- Four synthetic reference journeys covering content, lead intake, conversation, and commerce-operations learning; one is implemented as the complete interactive Streamlit journey.
- Planning, approval, and execution Harness documentation.
- Platform status map separating runnable public capabilities, architecture references, and future adapter candidates.
- Responsible-use, security, contribution, and community governance documentation.
- Original SVG hero and platform map with no third-party logos, plus a screenshot of the synthetic Streamlit UI.
- 45 automated tests covering the core, CLI, providers, modules, and complete Streamlit journey.
- 92% statement coverage for the `src/export_sales_copilot` Python package in the local v0.1.0 release check; the coverage scope excludes `app.py`.

### Safety

- Built-in CLI and Streamlit execution are mock-only and cannot send email, social messages, CRM updates, or storefront changes. Library extensions must explicitly declare `external_side_effects=False`; live or undeclared adapters are rejected.
- No real customer, contact, account, internal identifier, business message, credential, or private repository implementation is included.
- External platform names are documented for interoperability context only and do not imply affiliation or current integration.
