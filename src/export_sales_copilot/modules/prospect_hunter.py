"""Transparent, deterministic qualification heuristics."""

from __future__ import annotations

from typing import List

from ..models import Lead, Qualification


class ProspectHunter:
    def qualify(self, lead: Lead) -> Qualification:
        score = 0
        reasons: List[str] = []
        if lead.contact.company.strip():
            score += 25
            reasons.append("company identified")
        if lead.need.strip():
            score += 30
            reasons.append("need stated")
        if lead.source.strip():
            score += 15
            reasons.append("source recorded")
        if lead.contact.email.strip() or lead.contact.phone.strip():
            score += 10
            reasons.append("contact route available")
        if lead.consent:
            score += 20
            reasons.append("contact consent recorded")
        else:
            reasons.append("contact consent missing")
        decision = "qualified" if score >= 70 and lead.consent else "review"
        return Qualification(score=min(score, 100), decision=decision, reasons=tuple(reasons))
