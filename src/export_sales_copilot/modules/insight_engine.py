"""Aggregate non-sensitive workflow outcomes into simple operational metrics."""

from __future__ import annotations

from collections import Counter
from typing import Any, Dict, Iterable, Mapping

from ..models import ActionResult


class InsightEngine:
    def summarize_results(self, results: Iterable[ActionResult]) -> Dict[str, Any]:
        items = list(results)
        counts = Counter(item.status for item in items)
        return {
            "total_actions": len(items),
            "status_counts": dict(sorted(counts.items())),
            "mock_only": all(item.adapter == "mock" for item in items) if items else True,
        }

    def summarize_audit(self, records: Iterable[Mapping[str, Any]]) -> Dict[str, Any]:
        items = list(records)
        decisions = Counter(str(item.get("decision", "unknown")) for item in items)
        return {"total_events": len(items), "decision_counts": dict(sorted(decisions.items()))}
