"""Persistence adapters for resumable workflow state."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Dict, Optional, Union

from ..models import WorkflowState, canonical_json


class MemoryWorkflowStateStore:
    def __init__(self) -> None:
        self._states: Dict[str, WorkflowState] = {}

    def load(self, workflow_id: str) -> Optional[WorkflowState]:
        state = self._states.get(workflow_id)
        return WorkflowState.from_dict(state.to_dict()) if state is not None else None

    def save(self, state: WorkflowState) -> None:
        self._states[state.workflow_id] = WorkflowState.from_dict(state.to_dict())


class JsonWorkflowStateStore:
    """Store one workflow state as JSON, using atomic replacement on save."""

    def __init__(self, path: Union[str, Path]) -> None:
        self.path = Path(path)

    def load(self, workflow_id: str) -> Optional[WorkflowState]:
        if not self.path.exists():
            return None
        with self.path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
        state = WorkflowState.from_dict(data)
        if state.workflow_id != workflow_id:
            return None
        return state

    def save(self, state: WorkflowState) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        descriptor, temporary_path = tempfile.mkstemp(
            prefix=".{}-".format(self.path.name),
            suffix=".tmp",
            dir=str(self.path.parent),
            text=True,
        )
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
                handle.write(canonical_json(state.to_dict()))
                handle.write("\n")
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary_path, self.path)
        except BaseException:
            try:
                os.unlink(temporary_path)
            except FileNotFoundError:
                pass
            raise
