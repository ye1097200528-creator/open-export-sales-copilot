# Changelog

本项目的重要变化记录在此。版本采用 [Semantic Versioning](https://semver.org/) 思路；在 `0.x` 阶段，公共接口仍可能调整。

## [Unreleased]

### Planned

- Expand fail-closed policy and safety evaluation fixtures.
- Document the generic adapter capability contract.
- Add more fully synthetic, reproducible reference journeys.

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
