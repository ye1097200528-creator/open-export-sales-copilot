"""Small, dependency-free PII redaction helpers for logs and audit events."""

from __future__ import annotations

import re
from typing import Any, Mapping

EMAIL_PATTERN = re.compile(r"(?<![\w.+-])[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}(?![\w.-])")
PHONE_PATTERN = re.compile(r"(?<!\w)(?:\+?\d[\d\s().-]{6,}\d)(?!\w)")
SENSITIVE_KEYS = {
    "address",
    "api_key",
    "approver",
    "body",
    "contact_name",
    "email",
    "first_name",
    "last_name",
    "message",
    "mobile",
    "name",
    "notes",
    "phone",
    "recipient",
    "secret",
    "telephone",
    "token",
}


def redact_text(value: str) -> str:
    value = EMAIL_PATTERN.sub("[REDACTED_EMAIL]", value)
    return PHONE_PATTERN.sub("[REDACTED_PHONE]", value)


def redact_pii(value: Any, key: str = "") -> Any:
    """Return a redacted copy of nested JSON-like data.

    Known PII-bearing fields are replaced wholesale while incidental emails and
    phone numbers embedded in other strings are pattern-redacted.  Inputs are
    never modified.
    """

    normalized_key = key.casefold().replace("-", "_")
    if normalized_key in SENSITIVE_KEYS and value not in (None, ""):
        return "[REDACTED]"
    if isinstance(value, Mapping):
        return {str(item_key): redact_pii(item_value, str(item_key)) for item_key, item_value in value.items()}
    if isinstance(value, tuple):
        return tuple(redact_pii(item) for item in value)
    if isinstance(value, list):
        return [redact_pii(item) for item in value]
    if isinstance(value, str):
        return redact_text(value)
    return value
