---
name: sic-primary-tenant-not-backfillable
description: primary_tenant docs live in other teams' per-tenant client-upload buckets and are processed in place via ingest_object, so the scan-based backfill (by_filter) cannot reach them.
metadata:
  type: reference
  repo: search-infra-connector
---

- **Where tenant docs live.** Real `primary_tenant` objects sit in `*.client-document-uploads.<env>.9fin.net` (granted via `additional_ingestion_source_bucket_arns` in `document_ingestion_infra` tfvars), owned by another team, arbitrary keys, processed in place through the `ingest_object` attribute that document-extraction's `_publish_tenant_chunks` sets (prioritized queue). See [[sic-ingestion-queue-wire-contract]].
- **Why backfill misses them.** `iterate_type_agnostic_documents` lists only the canonical `type_agnostic/primary_tenant/` prefix of the shared `elasticsearch-ingestion-<env>` bucket (config maps the scheme there), and `backfill_documents_by_filter` builds `IngestSource(scheme, uuids)` with no `source_bucket`/`source_key`, so it neither finds nor points at the external objects.
- **Replication.** Those buckets carry no prod-to-staging replication promise, so a staging catch-up has nothing to catch up for tenants anyway (Rain, PR #422 review); the merged `staging-replication-catchup.yml` matrix is `primary`, `primary_private` only.
- **How to apply:** keep `primary_tenant` out of scan-driven backfill/catch-up matrices; covering it would need a new external-bucket scanner that emits `ingest_object` messages plus a replication guarantee from the owning team.
