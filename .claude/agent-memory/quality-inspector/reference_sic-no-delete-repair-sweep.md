---
name: sic-no-delete-repair-sweep
description: search-infra-connector's only sweeps re-enqueue existing S3 type-agnostic artifacts — a manual backfill and, since #422, a daily staging-only replication catch-up — so nothing can ever revisit a document whose delete partially failed. Load whenever a review rationale leans on "a periodic scan will clean it up".
metadata:
  type: reference
  repo: search-infra-connector
---

# No sweep can repair a failed delete in search-infra-connector

- **Terraform schedules nothing** (`schedule_expression` has zero hits). The only timer is GitHub
  Actions: `staging-replication-catchup.yml` (cron `37 20 * * *`, #422/RTV-1378), **staging only**,
  schemes `primary` + `primary_private`, re-enqueuing artifacts whose S3 `LastModified` is within
  `lookback_hours` (default 48) to catch prod-replicated documents. Prod has no scheduled sweep.
- Both it and the manual `backfill-documents.yml` (`workflow_dispatch`, also `workflow_call`) drive
  `use_cases/operation.py:iterate_artifacts` — they **enumerate S3 artifacts and re-ingest**.
- Re-ingestion does clear stale chunks for a *still-existing* artifact, because
  `index_document_type_agnostic` begins with `del_document_type_agnostic`.
- **The corollary that catches people:** the DELETE path exists because the artifact is *gone* —
  `delete_type_agnostic_documents` `head`s it and returns early if it still exists. An
  artifact-enumerating sweep therefore **never** revisits a document whose ES delete partially
  failed; there is nothing left to enumerate.

**How to use this:** when a PR tolerates a partial failure because "orphans get swept", split the
claim by path — reindex (covered in staging daily, prod only by a manual backfill) vs. delete (never
covered). State the mechanism precisely, but don't re-litigate an accepted trade-off on that alone.

See [[search-infra-connector-inspection-guide]], [[es-delete-by-query-wire-contract]].
