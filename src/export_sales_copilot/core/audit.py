"""Append-only, hash-chained, privacy-redacted audit records."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Callable, Dict, List, Mapping, Optional, Tuple, Union

from ..models import canonical_json, stable_hash, utc_now
from .privacy import redact_pii


class AuditLog:
    def __init__(
        self,
        path: Optional[Union[str, Path]] = None,
        clock: Callable[[], str] = utc_now,
    ) -> None:
        self.path = Path(path) if path is not None else None
        self._clock = clock
        self._records: List[Dict[str, Any]] = []
        if self.path is not None and self.path.exists():
            self._load_existing()

    def _load_existing(self) -> None:
        assert self.path is not None
        previous = "GENESIS"
        with self.path.open("r", encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, start=1):
                if not line.strip():
                    continue
                record = json.loads(line)
                supplied_hash = record.get("record_hash", "")
                unsigned = dict(record)
                unsigned.pop("record_hash", None)
                if record.get("previous_hash") != previous or stable_hash(unsigned) != supplied_hash:
                    raise ValueError("audit chain is invalid at line {}".format(line_number))
                self._records.append(record)
                previous = supplied_hash

    @property
    def records(self) -> Tuple[Dict[str, Any], ...]:
        return tuple(json.loads(json.dumps(item)) for item in self._records)

    def append(
        self,
        event_type: str,
        workflow_id: str,
        decision: str,
        data: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        if not event_type or not decision:
            raise ValueError("event_type and decision are required")
        previous_hash = self._records[-1]["record_hash"] if self._records else "GENESIS"
        unsigned: Dict[str, Any] = {
            "sequence": len(self._records) + 1,
            "timestamp": self._clock(),
            "event_type": event_type,
            "workflow_id": workflow_id,
            "decision": decision,
            "data": redact_pii(dict(data or {})),
            "previous_hash": previous_hash,
        }
        record = dict(unsigned)
        record["record_hash"] = stable_hash(unsigned)
        if self.path is not None:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as handle:
                handle.write(canonical_json(record) + "\n")
                handle.flush()
        self._records.append(record)
        return json.loads(json.dumps(record))

    def verify(self) -> bool:
        previous = "GENESIS"
        for record in self._records:
            unsigned = dict(record)
            supplied_hash = unsigned.pop("record_hash", "")
            if unsigned.get("previous_hash") != previous or stable_hash(unsigned) != supplied_hash:
                return False
            previous = supplied_hash
        return True
