"""Command-line entry point for the fully synthetic, mock-only demo."""

from __future__ import annotations

import argparse
import json
from typing import Optional, Sequence

from .core.workflow import SalesCopilotWorkflow
from .modules.lead_intake import LeadIntake


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="export-sales-copilot",
        description="Offline-first, human-approved sales workflow reference demo.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    demo = subparsers.add_parser("demo", help="run a workflow with synthetic data")
    demo.add_argument(
        "--approve",
        action="store_true",
        help="create a local approval and execute mock adapters; never sends externally",
    )
    demo.add_argument("--pretty", action="store_true", help="pretty-print JSON output")
    return parser


def synthetic_lead():
    """Return fictional data reserved for local documentation and demos."""

    return LeadIntake().ingest(
        {
            "lead_id": "lead-demo-001",
            "contact_id": "contact-demo-001",
            "name": "Alex Example",
            "company": "Example Components Ltd",
            "email": "alex@example.invalid",
            "phone": "+1 202 555 0100",
            "region": "Example Region",
            "source": "synthetic_demo",
            "need": "a sample component sourcing overview",
            "notes": "Fictional record; not a real person or company.",
            "consent": True,
            "tags": ("demo", "synthetic"),
        }
    )


def run_demo(approve: bool = False):
    workflow = SalesCopilotWorkflow()
    lead = synthetic_lead()
    result = workflow.run(lead, approve=approve, approver="local-demo-human")
    if not approve:
        # The default command is intentionally a plan-only dry run.  Approval,
        # adapter calls, state changes, and audit output require --approve.
        return {
            "mode": "dry_run",
            "approval_required": True,
            "plan": result["prepared"]["plan"],
            "plan_hash": result["prepared"]["plan_hash"],
            "external_delivery": False,
        }
    return result


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "demo":
        output = run_demo(approve=args.approve)
        indent = 2 if args.pretty else None
        print(json.dumps(output, ensure_ascii=False, sort_keys=True, indent=indent))
        return 0
    raise AssertionError("unreachable command")


if __name__ == "__main__":
    raise SystemExit(main())
