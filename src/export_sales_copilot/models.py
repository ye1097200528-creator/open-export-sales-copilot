"""Serializable domain models used by the safety core and demo workflow."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Mapping, Tuple


def utc_now() -> str:
    """Return a compact, timezone-aware UTC timestamp."""

    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def canonical_json(value: Any) -> str:
    """Serialize JSON-compatible data in a stable form suitable for hashing."""

    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def stable_hash(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def _copy_mapping(value: Mapping[str, Any]) -> Dict[str, Any]:
    """Make a JSON-safe defensive copy and reject non-serializable payloads early."""

    return json.loads(json.dumps(dict(value), ensure_ascii=False, sort_keys=True))


@dataclass(frozen=True)
class Contact:
    contact_id: str
    name: str
    company: str
    email: str = ""
    phone: str = ""
    region: str = ""

    def to_dict(self) -> Dict[str, str]:
        return {
            "contact_id": self.contact_id,
            "name": self.name,
            "company": self.company,
            "email": self.email,
            "phone": self.phone,
            "region": self.region,
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "Contact":
        return cls(
            contact_id=str(data.get("contact_id", "")),
            name=str(data.get("name", "")),
            company=str(data.get("company", "")),
            email=str(data.get("email", "")),
            phone=str(data.get("phone", "")),
            region=str(data.get("region", "")),
        )


@dataclass(frozen=True)
class Lead:
    lead_id: str
    contact: Contact
    source: str
    need: str
    notes: str = ""
    consent: bool = False
    tags: Tuple[str, ...] = ()
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "lead_id": self.lead_id,
            "contact": self.contact.to_dict(),
            "source": self.source,
            "need": self.need,
            "notes": self.notes,
            "consent": self.consent,
            "tags": list(self.tags),
            "metadata": _copy_mapping(self.metadata),
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "Lead":
        contact_data = data.get("contact", {})
        if not isinstance(contact_data, Mapping):
            raise ValueError("contact must be an object")
        metadata = data.get("metadata", {})
        if not isinstance(metadata, Mapping):
            raise ValueError("metadata must be an object")
        tags = data.get("tags", ())
        if isinstance(tags, str):
            tags = (tags,)
        return cls(
            lead_id=str(data.get("lead_id", "")),
            contact=Contact.from_dict(contact_data),
            source=str(data.get("source", "")),
            need=str(data.get("need", "")),
            notes=str(data.get("notes", "")),
            consent=bool(data.get("consent", False)),
            tags=tuple(str(tag) for tag in tags),
            metadata=_copy_mapping(metadata),
        )


@dataclass(frozen=True)
class Qualification:
    score: int
    decision: str
    reasons: Tuple[str, ...] = ()

    def to_dict(self) -> Dict[str, Any]:
        return {"score": self.score, "decision": self.decision, "reasons": list(self.reasons)}

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "Qualification":
        return cls(
            score=int(data.get("score", 0)),
            decision=str(data.get("decision", "review")),
            reasons=tuple(str(item) for item in data.get("reasons", ())),
        )


@dataclass(frozen=True)
class MessageDraft:
    channel: str
    subject: str
    body: str
    recipient: str
    language: str = "en"

    def to_dict(self) -> Dict[str, str]:
        return {
            "channel": self.channel,
            "subject": self.subject,
            "body": self.body,
            "recipient": self.recipient,
            "language": self.language,
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "MessageDraft":
        return cls(
            channel=str(data.get("channel", "email")),
            subject=str(data.get("subject", "")),
            body=str(data.get("body", "")),
            recipient=str(data.get("recipient", "")),
            language=str(data.get("language", "en")),
        )


@dataclass(frozen=True)
class RiskAssessment:
    allowed: bool
    level: str
    reasons: Tuple[str, ...] = ()

    def to_dict(self) -> Dict[str, Any]:
        return {"allowed": self.allowed, "level": self.level, "reasons": list(self.reasons)}

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "RiskAssessment":
        return cls(
            allowed=bool(data.get("allowed", False)),
            level=str(data.get("level", "high")),
            reasons=tuple(str(item) for item in data.get("reasons", ())),
        )


@dataclass(frozen=True)
class Action:
    action_id: str
    kind: str
    target: str
    payload: Mapping[str, Any]
    idempotency_key: str
    requires_approval: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return {
            "action_id": self.action_id,
            "kind": self.kind,
            "target": self.target,
            "payload": _copy_mapping(self.payload),
            "idempotency_key": self.idempotency_key,
            "requires_approval": self.requires_approval,
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "Action":
        payload = data.get("payload", {})
        if not isinstance(payload, Mapping):
            raise ValueError("action payload must be an object")
        return cls(
            action_id=str(data.get("action_id", "")),
            kind=str(data.get("kind", "")),
            target=str(data.get("target", "")),
            payload=_copy_mapping(payload),
            idempotency_key=str(data.get("idempotency_key", "")),
            requires_approval=bool(data.get("requires_approval", True)),
        )


@dataclass(frozen=True)
class ActionPlan:
    plan_id: str
    lead_id: str
    qualification: Qualification
    draft: MessageDraft
    risk: RiskAssessment
    actions: Tuple[Action, ...]
    created_at: str = field(default_factory=utc_now)
    version: int = 1

    def to_dict(self) -> Dict[str, Any]:
        return {
            "plan_id": self.plan_id,
            "lead_id": self.lead_id,
            "qualification": self.qualification.to_dict(),
            "draft": self.draft.to_dict(),
            "risk": self.risk.to_dict(),
            "actions": [action.to_dict() for action in self.actions],
            "created_at": self.created_at,
            "version": self.version,
        }

    @property
    def plan_hash(self) -> str:
        """Fingerprint every executable and review-relevant field in the plan."""

        return stable_hash(self.to_dict())

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "ActionPlan":
        return cls(
            plan_id=str(data.get("plan_id", "")),
            lead_id=str(data.get("lead_id", "")),
            qualification=Qualification.from_dict(data.get("qualification", {})),
            draft=MessageDraft.from_dict(data.get("draft", {})),
            risk=RiskAssessment.from_dict(data.get("risk", {})),
            actions=tuple(Action.from_dict(item) for item in data.get("actions", ())),
            created_at=str(data.get("created_at", "")),
            version=int(data.get("version", 1)),
        )


@dataclass(frozen=True)
class ApprovalManifest:
    manifest_id: str
    plan_hash: str
    approved_action_ids: Tuple[str, ...]
    approver: str
    approved_at: str
    decision: str
    checksum: str
    version: int = 1

    def unsigned_dict(self) -> Dict[str, Any]:
        return {
            "manifest_id": self.manifest_id,
            "plan_hash": self.plan_hash,
            "approved_action_ids": list(self.approved_action_ids),
            "approver": self.approver,
            "approved_at": self.approved_at,
            "decision": self.decision,
            "version": self.version,
        }

    def to_dict(self) -> Dict[str, Any]:
        data = self.unsigned_dict()
        data["checksum"] = self.checksum
        return data

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "ApprovalManifest":
        return cls(
            manifest_id=str(data.get("manifest_id", "")),
            plan_hash=str(data.get("plan_hash", "")),
            approved_action_ids=tuple(str(item) for item in data.get("approved_action_ids", ())),
            approver=str(data.get("approver", "")),
            approved_at=str(data.get("approved_at", "")),
            decision=str(data.get("decision", "")),
            checksum=str(data.get("checksum", "")),
            version=int(data.get("version", 1)),
        )


@dataclass(frozen=True)
class ActionResult:
    action_id: str
    status: str
    adapter: str
    detail: Mapping[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "action_id": self.action_id,
            "status": self.status,
            "adapter": self.adapter,
            "detail": _copy_mapping(self.detail),
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "ActionResult":
        detail = data.get("detail", {})
        if not isinstance(detail, Mapping):
            detail = {}
        return cls(
            action_id=str(data.get("action_id", "")),
            status=str(data.get("status", "")),
            adapter=str(data.get("adapter", "")),
            detail=_copy_mapping(detail),
        )


@dataclass
class WorkflowState:
    workflow_id: str
    stage: str = "prepared"
    plan_hash: str = ""
    completed_action_ids: List[str] = field(default_factory=list)
    results: Dict[str, ActionResult] = field(default_factory=dict)
    attempts: int = 0
    updated_at: str = field(default_factory=utc_now)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "workflow_id": self.workflow_id,
            "stage": self.stage,
            "plan_hash": self.plan_hash,
            "completed_action_ids": list(self.completed_action_ids),
            "results": {key: value.to_dict() for key, value in sorted(self.results.items())},
            "attempts": self.attempts,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "WorkflowState":
        raw_results = data.get("results", {})
        if not isinstance(raw_results, Mapping):
            raw_results = {}
        return cls(
            workflow_id=str(data.get("workflow_id", "")),
            stage=str(data.get("stage", "prepared")),
            plan_hash=str(data.get("plan_hash", "")),
            completed_action_ids=[str(item) for item in data.get("completed_action_ids", ())],
            results={str(key): ActionResult.from_dict(value) for key, value in raw_results.items()},
            attempts=int(data.get("attempts", 0)),
            updated_at=str(data.get("updated_at", utc_now())),
        )


@dataclass(frozen=True)
class PreparedWorkflow:
    lead: Lead
    plan: ActionPlan

    def to_dict(self) -> Dict[str, Any]:
        return {"lead": self.lead.to_dict(), "plan": self.plan.to_dict(), "plan_hash": self.plan.plan_hash}
