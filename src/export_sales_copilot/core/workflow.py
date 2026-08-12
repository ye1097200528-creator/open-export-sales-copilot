"""End-to-end qualification, drafting, review, approval, and mock execution."""

from __future__ import annotations

from typing import Any, Dict, Optional

from ..models import ApprovalManifest, Lead, PreparedWorkflow, WorkflowState
from ..modules.content_studio import ContentStudio
from ..modules.outreach_copilot import OutreachCopilot
from ..modules.prospect_hunter import ProspectHunter
from ..providers.base import DraftProvider
from ..providers.deterministic import DeterministicProvider
from .approval import ApprovalAuthority
from .audit import AuditLog
from .execution import ActionExecutor, MockActionAdapter
from .risk import RiskPolicy
from .suppression import SuppressionList


class SalesCopilotWorkflow:
    def __init__(
        self,
        provider: Optional[DraftProvider] = None,
        suppression: Optional[SuppressionList] = None,
        audit: Optional[AuditLog] = None,
        authority: Optional[ApprovalAuthority] = None,
        executor: Optional[ActionExecutor] = None,
    ) -> None:
        self.provider = provider or DeterministicProvider()
        self.suppression = suppression or SuppressionList()
        self.audit = audit or AuditLog()
        self.authority = authority or ApprovalAuthority()
        self.prospect_hunter = ProspectHunter()
        self.content_studio = ContentStudio(self.provider)
        self.risk_policy = RiskPolicy()
        self.outreach_copilot = OutreachCopilot()
        self.executor = executor or ActionExecutor(
            authority=self.authority,
            adapter=MockActionAdapter(),
            suppression=self.suppression,
            audit=self.audit,
        )

    def prepare(self, lead: Lead) -> PreparedWorkflow:
        qualification = self.prospect_hunter.qualify(lead)
        draft = self.content_studio.draft_outreach(lead, qualification)
        risk = self.risk_policy.assess(lead, draft, self.suppression)
        plan = self.outreach_copilot.build_plan(lead, qualification, draft, risk)
        self.audit.append(
            "plan_prepared",
            plan.plan_id,
            "review_required",
            {
                "lead_id": lead.lead_id,
                "plan_hash": plan.plan_hash,
                "qualification": qualification.decision,
                "risk_allowed": risk.allowed,
            },
        )
        return PreparedWorkflow(lead=lead, plan=plan)

    def approve(self, prepared: PreparedWorkflow, approver: str) -> ApprovalManifest:
        manifest = self.authority.approve(prepared.plan, approver=approver)
        self.audit.append(
            "approval_decision",
            prepared.plan.plan_id,
            "approved",
            {
                "manifest_id": manifest.manifest_id,
                "plan_hash": manifest.plan_hash,
                "approver": manifest.approver,
            },
        )
        return manifest

    def execute(
        self,
        prepared: PreparedWorkflow,
        manifest: Optional[ApprovalManifest],
        state: Optional[WorkflowState] = None,
    ) -> WorkflowState:
        return self.executor.execute(prepared.plan, manifest, state=state)

    def run(self, lead: Lead, approve: bool = False, approver: str = "demo-human") -> Dict[str, Any]:
        prepared = self.prepare(lead)
        output: Dict[str, Any] = {
            "mode": "mock_approved" if approve else "dry_run",
            "prepared": prepared.to_dict(),
            "approval_required": True,
        }
        if not approve:
            return output
        manifest = self.approve(prepared, approver=approver)
        state = self.execute(prepared, manifest)
        output.update(
            {
                "manifest": manifest.to_dict(),
                "state": state.to_dict(),
                "audit": list(self.audit.records),
                "external_delivery": False,
            }
        )
        return output
