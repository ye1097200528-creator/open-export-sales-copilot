"""Explicit fail-closed errors surfaced by the safety boundary."""


class CopilotSafetyError(RuntimeError):
    """Base class for intentional workflow safety stops."""


class ApprovalRequiredError(CopilotSafetyError):
    """Execution was requested without an approval manifest."""


class ManifestInvalidError(CopilotSafetyError):
    """An approval manifest is incomplete, malformed, or tampered with."""


class PlanAlteredError(CopilotSafetyError):
    """The plan no longer matches the exact version that was approved."""


class RiskBlockedError(CopilotSafetyError):
    """The plan did not pass the generic safety and consent policy."""


class SuppressedContactError(CopilotSafetyError):
    """An action targets a contact that has opted out or is suppressed."""


class DuplicateActionError(CopilotSafetyError):
    """A plan contains ambiguous duplicate idempotency keys."""


class StateConflictError(CopilotSafetyError):
    """Saved workflow state belongs to a different plan or is inconsistent."""


class UnsafeAdapterError(CopilotSafetyError):
    """An adapter could cause external side effects and is not permitted here."""
