---
name: sic-artifact-scan-filter-semantics
description: backfill-documents-by-filter / iterate-artifacts have two mutually exclusive filters — time_since/time_window on the @timestamp tag (document date, costs one GetObjectTagging per object in the prefix) and modified_since on S3 LastModified (cheap listing prefilter). Plus staging volume figures.
metadata:
  type: reference
  repo: search-infra-connector
---

Verified on origin/main 2026-10-12 (after #422). `ArtifactFilter` lives in `src/domain/artifacts.py`.

- **`time_since`/`time_window` match the `@timestamp` tag**, the document's own date, not write time.
  Re-saves of old documents and backdated filings fall outside a "today" window. `time_window` is in
  days. `S3GatewayV2.iterate_type_agnostic_documents` must call `get_object_tagging` on every listed
  object before this filter can run, so a tag-filtered scan is O(prefix) serial tag reads — hours on
  staging `type_agnostic/primary/` (~570k objects), past `backfill-documents.yml`'s 60-minute timeout.
- **`modified_since` (workflow input `lookback_hours`) filters on the listing's `LastModified`** before
  any tag read, so it is cheap. It cannot be combined with `time_since`/`time_window` (validator
  rejects it). S3 replication **preserves the source `LastModified`** on the replica, which is what
  makes the daily staging catch-up work (see [[progressive-inference-event-loop]]).
- Offset-less CLI datetimes (`click.DateTime`) are coerced to UTC by a `field_validator`, so the old
  naive-vs-aware `TypeError` is fixed.
- Staging `type_agnostic/primary/` sees roughly 500–800 modified objects per day (2026-10, ~3.3k in 7
  days). `primary_tenant` is near-empty there — see [[sic-primary-tenant-not-backfillable]].
