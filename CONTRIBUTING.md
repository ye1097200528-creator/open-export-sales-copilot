# Contributing

Thanks for helping make export-sales operations safer and easier to understand.

## Good first contributions

- Add a synthetic workflow fixture.
- Propose a domain-specific safety policy or evaluation case.
- Improve Chinese or English documentation.
- Add an offline adapter template.
- Strengthen privacy, approval, idempotency, or recovery tests.

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
pytest
```

## Pull-request checklist

- Use only synthetic or public, properly licensed data.
- Keep all external side effects disabled by default.
- Add or update tests for behavioral changes.
- Do not include real credentials, customer data, internal paths, selectors, or IDs.
- Update both language versions when changing user-facing behavior.
- Explain new permissions and failure modes for any adapter.

By contributing, you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md)
and license your contribution under Apache-2.0.
