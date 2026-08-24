---
name: ingestion-schemes
description: How to register a new type-agnostic IngestionScheme in search-infra-connector, why IngestionScheme and IngestionName are distinct namespaces, and the tenant-partitioning specifics.
metadata:
  type: reference
  repo: search-infra-connector
---

## Registration checklist

A dual code + IaC change; no single CLAUDE.md captures the full set.

**Python (`src/`):**
- `domain/type_agnostic_doc.py` — add the enum member to `IngestionScheme`; update the `is_test`/`is_experiment`/`is_tenant` property sets.
- `config.py` — add an `IngestionSchemeConfig` entry to `INGESTION_SCHEME_CONFIG_MAP` (scheme name, `inference_model`, `class_model`/`class_model_flat`). Mirrors the Terraform scheme module.
- `externals/elasticsearch.py` — scheme branching in `__get_index_actions_typed_index` and `del_document_type_agnostic`. Schemes that must not dual-index into legacy typed indexes gate here plus via `dual_index_public_pdfs` in `domain/event.py`.
- `adaptors/to_type_agnostic_doc.py` — `flatten_type_agnostic_document` and `aggregate_type_agnostic_document` map every field by hand; a new metadata field must land in **both**.

**Terraform:**
- `terraform/document_ingestion_infra/ingestion_scheme.tf` — add `module "document_ingestion_scheme__<name>"`. Always this child module, never the top-level root.
- Component templates under `document_ingestion_infra/static/component_templates/mappings/` are `"dynamic": "strict"`, so a new `_source` field must be added or ES rejects the doc.

Scheme resolution from S3 is automatic: `sqs.py.__resolve_ingest_scheme` does `IngestionScheme(path_parts[1])` for `type_agnostic/{scheme}/…` keys, so no forward-map entry is needed. `reapply_index_schema`/`reopen_indexes` work by index pattern and pick up new schemes automatically.

## `IngestionScheme` vs `IngestionName` — two namespaces, easily conflated

- **`IngestionScheme`** (`domain/type_agnostic_doc.py`) is a **single token**: `primary`, `primary_test`, `primary_private`, `primary_tenant`, `primary_tenant_test`, `experiment_*`.
- **`IngestionName`** (`domain/data_source_v2.py`) is a **compound** `<data_source>-<pipeline>`: `public_pdfs-body_search`, `private_pdfs-body_search`. Bridged to schemes only by `EVENT_INGESTION_SCHEME_FORWARD_CONFIG_MAP`.

A pipeline token like `body_search` is therefore never a valid scheme, and one path segment cannot express public-vs-private. See [[private-bucket-scheme-resolution]] for the hazard that creates.

## Tenant partitioning

The `document_ingestion_scheme` module with `partition = "tenant"` builds an ingest pipeline that lowercases `tenant_id` and sets `_index = type_agnostic-<scheme>-{{tenant_id}}`, so each tenant gets its own backing index, auto-created by the `type_agnostic-<scheme>-*` template and covered by the alias. `tenant_id` is mapped `constant_keyword` — valid because each per-tenant index holds one value.

Two routing layers: the gateway attaches `routing=<tenant_id>` to bulk actions when `scheme.is_tenant`, but the pipeline's `_index` rewrite is what actually isolates tenants. `tenant_id` lives in the S3 doc body, not an SQS attribute or S3 tag.

**Shard-skip gotcha in tests:** the `_shards.skipped` signal comes from the `constant_keyword` can_match pre-filter, not from `routing`. can_match only runs above `pre_filter_shard_size` (default 128), so with a couple of single-shard tenant indices `skipped` stays 0. Pass `pre_filter_shard_size=1` **and** a term filter on `tenant_id`. No existing gateway method surfaces `_shards`, so this needs the raw client.

**Recurring pattern:** ES-gateway capability lands before live-path wiring. Don't assume a code path is unused just because no caller exists on the current branch.
