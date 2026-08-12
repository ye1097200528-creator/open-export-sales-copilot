# Security policy

## Supported versions

Security fixes are provided for the latest released minor version.

## Reporting a vulnerability

Please do not open a public issue for a suspected vulnerability or accidental
data exposure. Use GitHub's private vulnerability reporting for this repository.
Include a minimal reproduction, affected version, impact, and any suggested
mitigation. Please do not test against systems or accounts you do not own.

## Data-safety defaults

- The bundled demo is offline and uses synthetic data.
- Email, CRM, social, and commerce adapters are mocks; they do not perform live writes.
- External actions must fail closed unless an explicit approval matches the plan.
- Local `.env`, credentials, browser sessions, state, logs, and private data are ignored.
- Audit output should be redacted before it is shared.

Before adding a live adapter, contributors must document its permissions,
rate limits, consent model, failure modes, and test strategy. Never commit real
customer messages, credentials, cookies, platform identifiers, or browser profiles.
