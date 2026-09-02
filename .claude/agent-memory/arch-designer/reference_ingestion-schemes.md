---
name: ingestion-schemes
description: How to register a new type-agnostic IngestionScheme in search-infra-connector — code + IaC + workflow enumeration points, why the composed component-template list and class_model_flat are one contract, why last_inferred_at is a gate not a carrier, IngestionScheme vs IngestionName, and tenant partitioning.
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

Scheme resolution from S3 is automatic: `sqs.py.__resolve_ingest_scheme` does `IngestionScheme(path_parts[1])` for `type_agnostic/{scheme}/…` keys, so no forward-map entry is needed.

**But enumeration is NOT automatic** — `reapply-es-index-schema` / `reopen-es-indexes` are driven by hard-coded `for scheme in primary primary_private primary_test …` loops in `.github/workflows/document-ingestion-infra-deploy-{staging,prod}.yml` (3 occurrences per file). Miss them and the new collection silently never gets schema reapply or stale-index reopen. `terraform/es_roles.tf` (the **legacy top-level root**, separate deploy) also needs the `type_agnostic-<scheme>-*` pattern added to `semantic_searcher` and `pdf_documents_reader`, or nothing can read the collection.

## Composed-template list ↔ flat model are one contract

Every scheme to date passes `local.component_templates_primary` (or `_tenant` = primary + multi_tenant). The module's `component_templates` var accepts a subset, but **no scheme has ever used one**, and doing so is not free: the index template sets `mappings = {"dynamic": "strict"}` and every component-template JSON is `"dynamic": "strict"` too. Bulk `_source` is `model_dump(by_alias=True, exclude_none=True)`, so optional fields vanish — but **required** ones don't. `DocumentEmbeddingJinaV3.text` is required, so any scheme whose template list omits `document_embedding__jina_v3` must also ship its own `class_model_flat`; reusing `TypeAgnosticDocumentFlat` fails on the first bulk action. A trimmed template list therefore always implies new domain models **and** a flatten/aggregate branch, because `adaptors/to_type_agnostic_doc.py` hand-maps ~55 primary-shape fields.

## `last_inferred_at` is a boolean gate, not a data carrier

`group_events_by_path` only tests `LAST_INFERRED_AT_TAG in tags`; the value is `datetime.now(timezone.utc).isoformat()` stamped in `s3.py.__tag_type_agnostic_document` and never read as data. Embeddings live in the S3 object **body** (`chunk.text_embedding`). So "attach a precomputed embedding" = write it in the body + set the tag — no code change. S3 tags cap at 10 per object / 256 chars per value, so they can never carry a vector. Hazard: `PutObject` and `PutObjectTagging` each raise an EventBridge event; the untagged first event routes to the INFER path and can overwrite the supplied embedding. Producers must PUT with the `x-amz-tagging` header so only one, already-tagged event fires.

## `IngestionScheme` vs `IngestionName` — two namespaces, easily conflated

- **`IngestionScheme`** (`domain/type_agnostic_doc.py`) is a **single token**: `primary`, `primary_test`, `primary_private`, `primary_tenant`, `primary_tenant_test`, `experiment_*`.
- **`IngestionName`** (`domain/data_source_v2.py`) is a **compound** `<data_source>-<pipeline>`: `public_pdfs-body_search`, `private_pdfs-body_search`. Bridged to schemes only by `EVENT_INGESTION_SCHEME_FORWARD_CONFIG_MAP`.

A pipeline token like `body_search` is therefore never a valid scheme, and one path segment cannot express public-vs-private. See [[private-bucket-scheme-resolution]] for the hazard that creates.

## Tenant partitioning

The `document_ingestion_scheme` module with `partition = "tenant"` builds an ingest pipeline that lowercases `tenant_id` and sets `_index = type_agnostic-<scheme>-{{tenant_id}}`, so each tenant gets its own backing index, auto-created by the `type_agnostic-<scheme>-*` template and covered by the alias. `tenant_id` is mapped `constant_keyword` — valid because each per-tenant index holds one value.

Two routing layers: the gateway attaches `routing=<tenant_id>` to bulk actions when `scheme.is_tenant`, but the pipeline's `_index` rewrite is what actually isolates tenants. `tenant_id` lives in the S3 doc body, not an SQS attribute or S3 tag.

**Shard-skip gotcha in tests:** the `_shards.skipped` signal comes from the `constant_keyword` can_match pre-filter, not from `routing`. can_match only runs above `pre_filter_shard_size` (default 128), so with a couple of single-shard tenant indices `skipped` stays 0. Pass `pre_filter_shard_size=1` **and** a term filter on `tenant_id`. No existing gateway method surfaces `_shards`, so this needs the raw client.

**Recurring pattern:** ES-gateway capability lands before live-path wiring. Don't assume a code path is unused just because no caller exists on the current branch.
