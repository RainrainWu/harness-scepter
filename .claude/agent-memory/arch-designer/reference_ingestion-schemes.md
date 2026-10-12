---
name: ingestion-schemes
description: Registering a new type-agnostic IngestionScheme in search-infra-connector - the code+IaC touch points, the hard-coded workflow loops that enumeration is NOT automatic through, why the component-template list and class_model_flat are one contract, and IngestionScheme vs IngestionName.
metadata:
  type: reference
  repo: search-infra-connector
---

A dual code + IaC change; no single CLAUDE.md captures the full set.

**Code:** `domain/type_agnostic_doc.py` (enum member plus the `is_test`/`is_experiment`/`is_tenant`
property sets); `config.py` (`INGESTION_SCHEME_CONFIG_MAP` entry, mirroring the Terraform module);
`externals/elasticsearch.py` (scheme branching in `__get_index_actions_typed_index` and
`del_document_type_agnostic`); `adaptors/to_type_agnostic_doc.py` (`flatten_…` and `aggregate_…`
map every field **by hand**, so a new metadata field must land in both).
**IaC:** a `module "document_ingestion_scheme__<name>"` in
`terraform/document_ingestion_infra/ingestion_scheme.tf` — always that child module, never the
top-level root. Component templates are `"dynamic": "strict"`, so a new `_source` field must be
added there or ES rejects the doc.

Scheme resolution from the message *is* automatic (`sqs.py.__resolve_ingest_scheme` does
`IngestionScheme(<ingest_scheme attr> or path_parts[1])`), **but enumeration is not.** `reapply-es-index-schema` and
`reopen-es-indexes` are driven by hard-coded `for scheme in primary primary_private …` loops in
`.github/workflows/document-ingestion-infra-deploy-{staging,prod}.yml` (3 occurrences per file).
Miss them and the new collection silently never gets schema reapply or stale-index reopen. The
legacy top-level `terraform/es_roles.tf` also needs the `type_agnostic-<scheme>-*` pattern added to
`semantic_searcher` and `pdf_documents_reader`, or nothing can read the collection.

**The composed template list and the flat model are one contract.** Every scheme to date passes
`local.component_templates_primary` (or `_tenant`). The module accepts a subset, but that is not
free: index template and every component template are `"dynamic": "strict"`, and bulk `_source` is
`model_dump(by_alias=True, exclude_none=True)` — optional fields vanish, required ones don't. A
required field like `DocumentEmbeddingJinaV3.text` means any scheme omitting that component template
must also ship its own `class_model_flat`; reusing `TypeAgnosticDocumentFlat` fails on the first bulk
action. So a trimmed template list always implies new domain models **and** a flatten/aggregate
branch over ~55 hand-mapped fields.

**`last_inferred_at` is a boolean gate, not a data carrier.** `group_events_by_path` only tests tag
presence; the value is never read. Embeddings live in the S3 object **body**, and S3 tags cap at 10
per object / 256 chars, so they can never carry a vector. S3 writes no longer trigger anything
(bucket notifications removed in #420); the routing decision happens when the producer's message is
consumed, so the tag must already be on the object by then.

**`IngestionScheme` vs `IngestionName` — two namespaces, easily conflated.** `IngestionScheme` is a
**single token** (`primary`, `primary_private`, `primary_tenant`, `experiment_*`). `IngestionName`
(`domain/data_source_v2.py`) is a **compound** `<data_source>-<pipeline>` (`public_pdfs-body_search`),
bridged to schemes only by `EVENT_INGESTION_SCHEME_FORWARD_CONFIG_MAP`. A pipeline token like
`body_search` is never a valid scheme, and one path segment cannot express public-vs-private — see
[[sic-ingestion-queue-wire-contract]].

**Tenant partitioning.** `partition = "tenant"` builds an ingest pipeline that lowercases `tenant_id`
and rewrites `_index` to `type_agnostic-<scheme>-{{tenant_id}}`; `tenant_id` is mapped
`constant_keyword` and lives in the S3 doc body, not an attribute or tag. Two routing layers: the
gateway attaches `routing=<tenant_id>`, but the pipeline's `_index` rewrite is what actually isolates
tenants. In tests, the `_shards.skipped` signal comes from the `constant_keyword` can_match pre-filter,
which only runs above `pre_filter_shard_size` (default 128) — pass `pre_filter_shard_size=1` **and** a
`tenant_id` term filter, via the raw client (no gateway method surfaces `_shards`).

**Recurring pattern:** ES-gateway capability lands before live-path wiring. Don't assume a code path
is unused just because no caller exists on the current branch. See [[time-partition-module]].
