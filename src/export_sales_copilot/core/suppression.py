"""Time-of-use unsubscribe and suppression enforcement."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable, Dict, Tuple, Union

from ..models import Action, Contact, utc_now
from .errors import SuppressedContactError


def normalize_identifier(value: str) -> str:
    value = value.strip().casefold()
    if "@" in value:
        return value
    digits = re.sub(r"\D", "", value)
    if len(digits) >= 7:
        return digits
    return value


@dataclass(frozen=True)
class SuppressionEntry:
    identifier: str
    reason: str
    source: str
    created_at: str

    def to_dict(self) -> Dict[str, str]:
        return {
            "identifier": self.identifier,
            "reason": self.reason,
            "source": self.source,
            "created_at": self.created_at,
        }


class SuppressionList:
    def __init__(self, clock: Callable[[], str] = utc_now) -> None:
        self._clock = clock
        self._entries: Dict[str, SuppressionEntry] = {}

    @property
    def entries(self) -> Tuple[SuppressionEntry, ...]:
        return tuple(self._entries[key] for key in sorted(self._entries))

    def suppress(self, identifier: str, reason: str = "unsubscribe", source: str = "manual") -> SuppressionEntry:
        normalized = normalize_identifier(identifier)
        if not normalized:
            raise ValueError("suppression identifier is required")
        entry = SuppressionEntry(normalized, reason, source, self._clock())
        self._entries[normalized] = entry
        return entry

    def unsubscribe(self, contact: Union[Contact, str], source: str = "inbound") -> Tuple[SuppressionEntry, ...]:
        if isinstance(contact, Contact):
            identifiers = [contact.contact_id, contact.email, contact.phone]
        else:
            identifiers = [contact]
        return tuple(
            self.suppress(identifier, reason="unsubscribe", source=source)
            for identifier in identifiers
            if identifier.strip()
        )

    def is_suppressed(self, value: Union[Contact, str]) -> bool:
        if isinstance(value, Contact):
            identifiers = (value.contact_id, value.email, value.phone)
            return any(
                normalize_identifier(identifier) in self._entries
                for identifier in identifiers
                if identifier.strip()
            )
        return normalize_identifier(value) in self._entries

    def assert_action_allowed(self, action: Action) -> None:
        if action.target and self.is_suppressed(action.target):
            raise SuppressedContactError("action target is on the suppression list")
