"""Offline planning for caller-supplied, synthetic target-account evidence.

This workflow deliberately has no discovery, browsing, email lookup, CRM, or
delivery capability.  It automatically organizes and policy-gates evidence
already supplied by the caller into a deterministic research plan.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from typing import Any, Dict, Iterable, List, Sequence, Tuple
from urllib.parse import urlparse

from ..models import stable_hash


def _require_day(value: str) -> str:
    try:
        return date.fromisoformat(value).isoformat()
    except (TypeError, ValueError) as exc:
        raise ValueError("day must be an ISO date in YYYY-MM-DD form") from exc


def _normalize_company(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", value.casefold())


def _normalize_domain(value: str) -> str:
    candidate = value.strip().casefold()
    if not candidate:
        return ""
    parsed = urlparse(candidate if "://" in candidate else "//{}".format(candidate))
    host = (parsed.hostname or "").rstrip(".")
    return host[4:] if host.startswith("www.") else host


def _complete_evidence_count(evidence: Sequence["PublicEvidence"]) -> int:
    return sum(1 for item in evidence if item.is_complete)


@dataclass(frozen=True)
class PublicEvidence:
    """A fact and source reference supplied by the caller; never fetched here."""

    source_url: str
    fact: str
    observed_on: str = ""

    @property
    def is_complete(self) -> bool:
        parsed = urlparse(self.source_url.strip())
        return parsed.scheme in {"http", "https"} and bool(parsed.netloc) and bool(self.fact.strip())

    def to_dict(self) -> Dict[str, str]:
        return {
            "source_url": self.source_url,
            "fact": self.fact,
            "observed_on": self.observed_on,
        }


@dataclass(frozen=True)
class TargetAccountCandidate:
    candidate_id: str
    company: str
    domain: str
    category: str
    target_conditions: Tuple[str, ...]
    evidence: Tuple[PublicEvidence, ...] = ()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "candidate_id": self.candidate_id,
            "company": self.company,
            "domain": self.domain,
            "category": self.category,
            "target_conditions": list(self.target_conditions),
            "evidence": [item.to_dict() for item in self.evidence],
        }


@dataclass(frozen=True)
class ResearchDecision:
    candidate_id: str
    company: str
    domain: str
    category: str
    target_conditions: Tuple[str, ...]
    review_status: str
    reasons: Tuple[str, ...]
    evidence_count: int
    duplicate_of: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "candidate_id": self.candidate_id,
            "company": self.company,
            "domain": self.domain,
            "category": self.category,
            "target_conditions": list(self.target_conditions),
            "review_status": self.review_status,
            "reasons": list(self.reasons),
            "evidence_count": self.evidence_count,
            "duplicate_of": self.duplicate_of,
        }


@dataclass(frozen=True)
class ResearchGroup:
    category: str
    target_condition: str
    candidate_ids: Tuple[str, ...]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "category": self.category,
            "target_condition": self.target_condition,
            "candidate_ids": list(self.candidate_ids),
        }


@dataclass(frozen=True)
class ResearchPlan:
    plan_id: str
    day: str
    decisions: Tuple[ResearchDecision, ...]
    groups: Tuple[ResearchGroup, ...]
    external_effects: str = "none"

    @property
    def eligible_candidate_ids(self) -> Tuple[str, ...]:
        return tuple(
            item.candidate_id
            for item in self.decisions
            if item.review_status == "policy_eligible"
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "plan_id": self.plan_id,
            "day": self.day,
            "decisions": [item.to_dict() for item in self.decisions],
            "groups": [item.to_dict() for item in self.groups],
            "external_effects": self.external_effects,
        }


class DailyTargetAccountAutomation:
    """Automatically create a no-network research plan from supplied evidence."""

    def run(
        self,
        candidates: Iterable[TargetAccountCandidate],
        day: str,
    ) -> ResearchPlan:
        normalized_day = _require_day(day)
        supplied = tuple(candidates)
        candidate_ids = [item.candidate_id.strip() for item in supplied]
        if any(not item for item in candidate_ids):
            raise ValueError("every candidate requires a candidate_id")
        if len(candidate_ids) != len(set(candidate_ids)):
            raise ValueError("candidate_id values must be unique")

        # Prefer the most evidenced record as the canonical duplicate winner,
        # with stable text keys as deterministic tie breakers.
        ranked = sorted(
            supplied,
            key=lambda item: (
                -_complete_evidence_count(item.evidence),
                item.candidate_id,
                _normalize_company(item.company),
                _normalize_domain(item.domain),
            ),
        )
        seen_companies: Dict[str, str] = {}
        seen_domains: Dict[str, str] = {}
        decisions: List[ResearchDecision] = []

        for candidate in ranked:
            company_key = _normalize_company(candidate.company)
            domain_key = _normalize_domain(candidate.domain)
            duplicate_of = seen_companies.get(company_key, "") if company_key else ""
            if not duplicate_of and domain_key:
                duplicate_of = seen_domains.get(domain_key, "")

            complete_evidence = tuple(item for item in candidate.evidence if item.is_complete)
            category = candidate.category.strip()
            conditions = tuple(sorted({item.strip() for item in candidate.target_conditions if item.strip()}))
            reasons: List[str] = []

            if duplicate_of:
                status = "blocked_duplicate"
                reasons.append("company or domain duplicates another supplied candidate")
            elif not complete_evidence:
                status = "manual_handoff"
                reasons.append("caller-supplied evidence is incomplete and requires manual review")
            elif not company_key or not domain_key or not category or not conditions:
                status = "manual_handoff"
                reasons.append("company, domain, category, and target conditions must be confirmed")
            else:
                status = "policy_eligible"
                reasons.append("caller-supplied evidence passed the automatic policy gate")

            if not duplicate_of:
                if company_key:
                    seen_companies[company_key] = candidate.candidate_id
                if domain_key:
                    seen_domains[domain_key] = candidate.candidate_id

            decisions.append(
                ResearchDecision(
                    candidate_id=candidate.candidate_id,
                    company=candidate.company,
                    domain=domain_key or candidate.domain,
                    category=category,
                    target_conditions=conditions,
                    review_status=status,
                    reasons=tuple(reasons),
                    evidence_count=len(complete_evidence),
                    duplicate_of=duplicate_of,
                )
            )

        ordered_decisions = tuple(sorted(decisions, key=lambda item: item.candidate_id))
        grouped: Dict[Tuple[str, str], List[str]] = {}
        for decision in ordered_decisions:
            if decision.review_status != "policy_eligible":
                continue
            for condition in decision.target_conditions:
                grouped.setdefault((decision.category, condition), []).append(decision.candidate_id)
        groups = tuple(
            ResearchGroup(category, condition, tuple(sorted(ids)))
            for (category, condition), ids in sorted(grouped.items())
        )
        fingerprint = {
            "version": 1,
            "day": normalized_day,
            "decisions": [item.to_dict() for item in ordered_decisions],
            "groups": [item.to_dict() for item in groups],
        }
        return ResearchPlan(
            plan_id="research-{}".format(stable_hash(fingerprint)[:16]),
            day=normalized_day,
            decisions=ordered_decisions,
            groups=groups,
        )

    def plan(
        self,
        candidates: Iterable[TargetAccountCandidate],
        day: str,
    ) -> ResearchPlan:
        """Compatibility spelling for callers that treat the output as a plan."""

        return self.run(candidates, day)


class DailyTargetAccountResearch(DailyTargetAccountAutomation):
    """Backward-compatible name; new code should use DailyTargetAccountAutomation."""
