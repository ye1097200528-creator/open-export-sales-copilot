---
name: engagement-drafts
description: Create evidence-grounded email and social engagement drafts for B2B export scenarios with privacy checks and mandatory human approval. Use when a user asks for outreach copy, follow-up drafts, reply options, or channel adaptations that must remain offline and unsent.
---

# Engagement drafts

Work from the repository root. Produce copy only; never send, post, schedule, or update a live system.

1. Separate supported facts from assumptions and unknowns. Remove unnecessary personal data and unsupported claims.
2. Run the deterministic dry-run journey to inspect its guarded draft plan:

   ```sh
   PYTHONPATH=src python -m export_sales_copilot.cli demo
   ```

3. Draft the requested channel variants from the user's authorized facts. Keep the call to action easy to decline and avoid urgency, guarantees, or invented personalization.
4. Show a compact risk check covering contact permission, sensitive data, claim support, and missing context.
5. Label every result `DRAFT — NOT SENT` and request human approval before any later external action.
6. Do not interpret CLI `--approve` as permission to contact anyone. It only executes synthetic mock adapters inside this repository.

Treat `examples/synthetic/engagement-request.json` as format guidance, never as business data.
