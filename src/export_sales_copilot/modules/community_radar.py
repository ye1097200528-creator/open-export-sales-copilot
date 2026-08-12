"""Offline signal extraction from user-supplied public-text snippets."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Tuple


@dataclass(frozen=True)
class CommunitySignal:
    topic: str
    strength: int
    evidence_count: int

    def to_dict(self):
        return {"topic": self.topic, "strength": self.strength, "evidence_count": self.evidence_count}


class CommunityRadar:
    DEFAULT_TOPICS = ("delivery", "quality", "pricing", "support", "sustainability")

    def scan(self, snippets: Iterable[str], topics: Iterable[str] = None) -> Tuple[CommunitySignal, ...]:
        normalized = [snippet.casefold() for snippet in snippets]
        signals: List[CommunitySignal] = []
        for topic in topics or self.DEFAULT_TOPICS:
            cleaned = str(topic).strip().casefold()
            if not cleaned:
                continue
            count = sum(text.count(cleaned) for text in normalized)
            if count:
                signals.append(CommunitySignal(cleaned, min(count * 20, 100), count))
        return tuple(sorted(signals, key=lambda item: (-item.strength, item.topic)))
