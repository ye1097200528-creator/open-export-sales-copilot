"""Idempotency tracking that prevents duplicate adapter calls."""

from __future__ import annotations

from typing import Dict, Mapping, Optional

from ..models import ActionResult


class InMemoryIdempotencyStore:
    def __init__(self) -> None:
        self._results: Dict[str, ActionResult] = {}

    def get(self, key: str) -> Optional[ActionResult]:
        return self._results.get(key)

    def complete(self, key: str, result: ActionResult) -> None:
        existing = self._results.get(key)
        if existing is not None and existing != result:
            raise ValueError("idempotency key is already associated with a different result")
        self._results[key] = result

    def to_dict(self) -> Dict[str, Mapping[str, object]]:
        return {key: result.to_dict() for key, result in sorted(self._results.items())}
