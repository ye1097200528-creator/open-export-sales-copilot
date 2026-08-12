"""Safety primitives for approval-gated, offline-first workflows."""

from .approval import ApprovalAuthority
from .audit import AuditLog
from .errors import (
    ApprovalRequiredError,
    CopilotSafetyError,
    DuplicateActionError,
    ManifestInvalidError,
    PlanAlteredError,
    RiskBlockedError,
    StateConflictError,
    SuppressedContactError,
    UnsafeAdapterError,
)
from .execution import ActionExecutor, MockActionAdapter
from .idempotency import InMemoryIdempotencyStore
from .privacy import redact_pii
from .risk import RiskPolicy
from .state import JsonWorkflowStateStore, MemoryWorkflowStateStore
from .suppression import SuppressionList
from .workflow import SalesCopilotWorkflow

__all__ = [
    "ActionExecutor",
    "ApprovalAuthority",
    "ApprovalRequiredError",
    "AuditLog",
    "CopilotSafetyError",
    "DuplicateActionError",
    "InMemoryIdempotencyStore",
    "JsonWorkflowStateStore",
    "ManifestInvalidError",
    "MemoryWorkflowStateStore",
    "MockActionAdapter",
    "PlanAlteredError",
    "RiskBlockedError",
    "RiskPolicy",
    "SalesCopilotWorkflow",
    "StateConflictError",
    "SuppressedContactError",
    "SuppressionList",
    "UnsafeAdapterError",
    "redact_pii",
]
