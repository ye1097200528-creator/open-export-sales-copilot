---
name: lead-intake
description: Normalize a supplied B2B export lead into a reviewable offline intake plan with qualification gaps, privacy checks, and next steps. Use when a user asks to structure, qualify, triage, or prepare a lead for human-reviewed CRM intake without contacting anyone.
---

# Lead intake

Work from the repository root and keep all source material local.

1. Confirm that the supplied content is authorized for processing. Minimize personal data and do not infer sensitive traits.
2. Run the deterministic dry-run journey:

   ```sh
   PYTHONPATH=src python -m export_sales_copilot.cli demo
   ```

3. Use its plan shape as a generic template. Normalize only facts present in the user's source into contact, organization, need, source, permission, evidence, unknowns, and proposed next step.
4. Mark missing facts as unknown. Never invent fit, consent, budget, authority, or timing.
5. Present a reviewable intake summary and qualification questions. Describe CRM work as a proposed mock action unless the user separately authorizes a connected system.
6. Do not use `--approve` for real-world approval. That flag only advances the repository's synthetic journey through mock adapters.

Treat `examples/synthetic/lead-intake.json` as format guidance, never as business data.
