---
name: sic-delete-event-head-guard
description: search-infra-connector drops a DeleteObject event while the S3 object still exists, so producers must delete before publishing, and a delete for an absent object is a safe no-op
metadata:
  type: reference
  repo: search-infra-connector
---

`delete_typed_documents` and `delete_type_agnostic_documents` (`src/use_cases/ingestion.py`) HEAD the object first and log "skipping deletion: … still exists in S3" if it is there.

- Ingestion-bucket notifications and EventBridge rules are gone (RTV-1377, #420), so every producer publishes its own ingestion events. One that publishes `DeleteObject` before the S3 delete orphans the ES doc — nothing re-announces it.
- The guard also makes "publish a delete for an object that is already gone" safe and idempotent (the ES delete-by-query removes 0). That lets a redelivery re-announce a revoke instead of acking silently.
- Never S3-delete on the redelivery path itself: a concurrent ingestion may just have written the object. Publish only, and let the HEAD guard decide.
- A typed delete cascades to an S3 delete of the type-agnostic copy and then publishes that copy's DELETE event itself (`event_standardization`, `TrafficSource.SELF_CONTINUATION`, #421) — the same delete-then-publish order.
