"""Normalize explicit input into a typed lead without network lookups."""

from __future__ import annotations

from typing import Any, Mapping

from ..models import Contact, Lead, stable_hash


def _as_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().casefold() in {"1", "yes", "true", "consented"}
    return bool(value)


class LeadIntake:
    REQUIRED_FIELDS = ("company", "need", "source")

    def ingest(self, data: Mapping[str, Any]) -> Lead:
        missing = [field for field in self.REQUIRED_FIELDS if not str(data.get(field, "")).strip()]
        if missing:
            raise ValueError("missing required lead fields: {}".format(", ".join(missing)))
        stable_input = {
            "company": str(data["company"]).strip(),
            "email": str(data.get("email", "")).strip().casefold(),
            "source": str(data["source"]).strip(),
        }
        lead_id = str(data.get("lead_id", "")).strip() or "lead-{}".format(stable_hash(stable_input)[:12])
        contact_id = str(data.get("contact_id", "")).strip() or "contact-{}".format(stable_hash(stable_input)[:12])
        raw_tags = data.get("tags", ())
        if isinstance(raw_tags, str):
            raw_tags = tuple(part.strip() for part in raw_tags.split(",") if part.strip())
        raw_metadata = data.get("metadata", {})
        if not isinstance(raw_metadata, Mapping):
            raise ValueError("metadata must be an object")
        return Lead(
            lead_id=lead_id,
            contact=Contact(
                contact_id=contact_id,
                name=str(data.get("name", "")).strip(),
                company=str(data["company"]).strip(),
                email=str(data.get("email", "")).strip(),
                phone=str(data.get("phone", "")).strip(),
                region=str(data.get("region", "")).strip(),
            ),
            source=str(data["source"]).strip(),
            need=str(data["need"]).strip(),
            notes=str(data.get("notes", "")).strip(),
            consent=_as_bool(data.get("consent", False)),
            tags=tuple(sorted({str(tag).strip() for tag in raw_tags if str(tag).strip()})),
            metadata=dict(raw_metadata),
        )
