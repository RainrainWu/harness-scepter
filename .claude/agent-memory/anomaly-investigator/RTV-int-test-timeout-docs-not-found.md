---
name: RTV-int-test-timeout-docs-not-found
description: Tenant integration test times out with docs not found → shard-start 503 on a new tenant index, and the retry waits the full 3600s SQS visibility
metadata:
  type: project
  repo: search-infra-connector
  status: fix-in-review
  last_seen: 2026-10-08
---
**Signature:** `test_index_and_route_tenant_documents` fails "Type-agnostic index: expected=True, actual=False"; consumer log "transient ingestion error, redriving message" with `es_status_code` 503, `es_error_reason` "start".
**Root cause:** a tenant's second doc hits `delete_by_query` while the auto-created tenant index's shards start; the message is left undeleted and reappears only after the queue's 3600s visibility, beyond the test's 300s poll. Since #414 the test publishes all docs at once, which makes the race likely.
**Discriminating check:** SigNoz warning with `es_error_reason: start` for the doc the test waited on.
**Fix:** RTV-1483 #430 (open, draft) — exponential visibility backoff (30s doubling, cap 3600s); needs `document_ingestion_infra` applied for `sqs:ChangeMessageVisibility`.
**Occurrences:**
- 2026-10-08 — staging — Deploy Staging run 37807589374 — passed on re-run.
- 2026-10-08 — prod — Deploy Production run 37824183201 — job green only via continue-on-error.
