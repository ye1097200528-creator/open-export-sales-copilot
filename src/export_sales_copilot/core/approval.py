"""Plan-bound human approval manifests."""

from __future__ import annotations

import hmac
from typing import Callable, Optional, Sequence

from ..models import ActionPlan, ApprovalManifest, stable_hash, utc_now
from .errors import ManifestInvalidError, PlanAlteredError


class ApprovalAuthority:
    """Create and validate checksummed approval manifests.

    The checksum is an integrity check, not a digital signature.  Its purpose is
    to make accidental edits fail closed and bind approval to the exact plan.
    """

    def __init__(self, clock: Callable[[], str] = utc_now) -> None:
        self._clock = clock

    def approve(
        self,
        plan: ActionPlan,
        approver: str,
        approved_action_ids: Optional[Sequence[str]] = None,
    ) -> ApprovalManifest:
        if not approver.strip():
            raise ValueError("approver is required")
        action_ids = (
            tuple(action.action_id for action in plan.actions)
            if approved_action_ids is None
            else tuple(approved_action_ids)
        )
        unsigned = {
            "manifest_id": "approval-{}".format(plan.plan_hash[:16]),
            "plan_hash": plan.plan_hash,
            "approved_action_ids": list(action_ids),
            "approver": approver.strip(),
            "approved_at": self._clock(),
            "decision": "approved",
            "version": 1,
        }
        return ApprovalManifest(checksum=stable_hash(unsigned), **unsigned)

    def validate(self, plan: ActionPlan, manifest: ApprovalManifest) -> None:
        if manifest.plan_hash != plan.plan_hash:
            raise PlanAlteredError("current plan does not match the approved plan hash")
        if manifest.decision != "approved":
            raise ManifestInvalidError("manifest decision is not approved")
        if not manifest.approver.strip() or not manifest.manifest_id:
            raise ManifestInvalidError("manifest is missing approval identity")
        expected_checksum = stable_hash(manifest.unsigned_dict())
        if not hmac.compare_digest(expected_checksum, manifest.checksum):
            raise ManifestInvalidError("manifest checksum is invalid")
        approved_ids = manifest.approved_action_ids
        if len(set(approved_ids)) != len(approved_ids):
            raise ManifestInvalidError("manifest contains duplicate action ids")
        plan_ids = {action.action_id for action in plan.actions}
        if not set(approved_ids).issubset(plan_ids):
            raise ManifestInvalidError("manifest references unknown actions")
        # Every action is explicitly listed.  A future adapter cannot silently
        # reinterpret a supposedly local action as an external side effect.
        missing = [action.action_id for action in plan.actions if action.action_id not in approved_ids]
        if missing:
            raise ManifestInvalidError("approval is missing required actions: {}".format(", ".join(missing)))
