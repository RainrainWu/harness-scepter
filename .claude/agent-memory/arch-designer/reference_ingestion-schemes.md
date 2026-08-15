---
name: ingestion-schemes
description: How to register a new type-agnostic IngestionScheme in search-infra-connector + tenant-partitioning specifics + the _shards.skipped gotcha for integration tests
metadata:
  type: reference
  repo: search-infra-connector
---

## Registration checklist

Adding a type-agnostic `IngestionScheme` is a dual code + IaC change; no single CLAUDE.md captures the full set:

**Python** (`src/`):
- `domain/type_agnostic_doc.py` — add enum member to `IngestionScheme`; update `is_test`/`is_experiment`/`is_tenant` property sets.
- `config.py` — add an `IngestionSchemeConfig` entry to `INGESTION_SCHEME_CONFIG_MAP` (scheme name + `inference_model` + `class_model`/`class_model_flat`). Mirrors the Terraform scheme module.
- `externals/elasticsearch.py` — scheme-specific branching in `__get_index_actions_typed_index` and `del_document_type_agnostic`. Schemes that must NOT dual-index into legacy typed indexes gate here + via `EventIngestionTypeAgnosticDoc.dual_index_public_pdfs` in `domain/event.py`.
- `adaptors/to_type_agnostic_doc.py` — `flatten_type_agnostic_document` and `aggregate_type_agnostic_document` map every model field by hand. Any new `DocumentMetadata*` field must land in BOTH.

**Terraform**:
- `terraform/document_ingestion_infra/ingestion_scheme.tf` — add `module "document_ingestion_scheme__<name>"` (partition + component_templates). Always in this child module invocation, never the top-level `terraform/` root.
- Component templates under `document_ingestion_infra/static/component_templates/mappings/` — `"dynamic": "strict"`, so any new `_source` field must be added or ES rejects the doc.

Scheme resolution from S3 is automatic: `externals/sqs.py.__parse_event_from_entry` extracts the key's path parts and `__resolve_ingest_scheme` does `IngestionScheme(path_parts[1])` for `type_agnostic/{scheme}/...` keys — no forward-map entry needed (`EVENT_INGESTION_SCHEME_FORWARD_CONFIG_MAP` is for typed v1 sources only). `create_aliases` iterates `INGESTION_CONFIG_MAP` (typed v1). `reapply_index_schema`/`reopen_indexes` operate by `es_indexes_pattern` and pick up new schemes automatically.

## `IngestionScheme` vs `IngestionName` — two namespaces, easily conflated

- **`IngestionScheme`** (`domain/type_agnostic_doc.py`) is a **single token**: `primary`, `primary_test`, `primary_private`, `primary_tenant`, `primary_tenant_test`, `experiment_*`.
- **`IngestionName`** (`domain/data_source_v2.py`) is a **compound** `<data_source>-<pipeline>`: `public_pdfs-body_search`, `private_pdfs-body_search`, `type_agnostic-primary`. Bridged to schemes only by `EVENT_INGESTION_SCHEME_FORWARD_CONFIG_MAP` in `sqs.py`.

A pipeline token like `body_search` is therefore never a valid scheme, and one path segment cannot express public-vs-private. See [[private-bucket-scheme-resolution]] for the full hazard this creates.

## Tenant partitioning (`PRIMARY_TENANT`, `PRIMARY_TENANT_TEST`)

The `document_ingestion_scheme` module with `partition = "tenant"` builds an ingest pipeline that lowercases `tenant_id` and sets `_index = type_agnostic-<scheme>-{{tenant_id}}`. Result: each tenant gets its own backing index (`type_agnostic-<scheme>-<tenant>`), auto-created by the `type_agnostic-<scheme>-*` template, all covered by the `-alias`. `tenant_id` is mapped `constant_keyword` (component template `document_metadata__multi_tenant__v1`) — valid because each per-tenant index holds a single tenant value.

Two routing layers:
1. On write, ES gateway attaches `routing=<tenant_id>` to bulk actions (`__get_index_actions_type_agnostic`, gated on `scheme.is_tenant`).
2. The pipeline `_index` rewrite is what actually isolates tenants into separate indices.

`tenant_id` lives in the S3 doc body (`TypeAgnosticDocumentTenant`) — NOT an SQS attribute, NOT an S3 tag.

## Shard-skip gotcha (tenant integration tests)

Each per-tenant index is `number_of_shards = 1`. The "unrelated shards skipped" signal (`_shards.skipped`) comes from the `constant_keyword` can_match pre-filter — NOT from `routing`. The can_match phase only runs above `pre_filter_shard_size` (default 128); with 2 tenants (~2 shards), `skipped` can be 0.

To make `_shards.skipped > 0` reliable, pass `pre_filter_shard_size=1` on the search AND include a term filter on `tenant_id`. `routing` alone does not reduce `_shards.total` across single-shard indices.

No existing gateway method does a routed/filtered search that surfaces `_shards`: `get_document_type_agnostic` uses a match query on the alias without routing; `semantic_search` takes only `index_id + knn`. A routing-aware ES call needs the raw client (`DEFAULT_ELASTICSEARCH_CLIENT` in `externals.elasticsearch`).

## Recurring pattern

**ES-gateway capability first, live-path wiring second.** New utilities (partial updates, tenant routing, etc.) often land on the ES gateway before any dispatcher calls them. When investigating a feature, don't assume a code path is unused just because no caller exists on the current branch — grep across recent PRs. See also [[sqs-message-attributes]] for the SQS-side conventions.
