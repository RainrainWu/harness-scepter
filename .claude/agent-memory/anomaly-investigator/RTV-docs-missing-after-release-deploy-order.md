---
name: RTV-docs-missing-after-release-deploy-order
description: Type-agnostic docs written to S3 but never indexed right after a release → bucket notifications removed before the self-publishing consumer image was live
metadata:
  type: project
  repo: search-infra-connector
  status: mitigated
  last_seen: 2026-10-08
---
**Signature:** S3 objects with no ES chunks clustered in a short post-release window; consumer logs show the type-agnostic write but no "populating … ingestion messages" after it.
**Root cause:** "Deploy Prod" (root Terraform) removed the notifications ~17:00 UTC; the consumer image with self-publishing went live ~17:30 via "Document Ingestion Infra / Deploy Production". The earlier push deploys were `cancelled` while awaiting approval.
**Discriminating check:** group consumer logs by `code.line.number` over time and map line numbers to commits with `git grep -n` per SHA; compare the two workflows' apply times.
**Fix:** 9 docs re-queued via `backfill-documents.yml` (runs 37833562083, 37833804880). Prevention: RTV-1484 #429 (open, draft) removes the extra approvals that let deploys queue and get cancelled. Deploy ordering itself has no guard yet.
**Occurrences:**
- 2026-10-08 — prod — 17:00–17:30 UTC — 9 primary docs unindexed, recovered.
