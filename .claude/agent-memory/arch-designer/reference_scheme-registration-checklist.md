---
name: scheme-registration-checklist
description: The cross-file checklist for adding a new type-agnostic IngestionScheme in search-infra-connector (Python enum + config + adaptors + terraform module + component template)
metadata:
  type: reference
  repo: search-infra-connector
---

Adding a new type-agnostic `IngestionScheme` in `search-infra-connector` is a dual code+IaC change that touches a fixed set of places. The full set is NOT captured in any single CLAUDE.md, so use this list:

Python (`src/`):
- `domain/type_agnostic_doc.py` — add enum member to `IngestionScheme`; update `is_test`/`is_experiment` (and any new `is_tenant`-style) property sets.
- `config.py` — add an `IngestionSchemeConfig` entry to `INGESTION_SCHEME_CONFIG_MAP` (scheme_name + inference_model). This is the Python mirror of the Terraform scheme module.
- `externals/elasticsearch.py` — scheme-specific branching lives in `__get_index_actions_typed_index` and `del_document_type_agnostic` (both `if scheme == PRIMARY_PRIVATE ... else PUBLIC`). New schemes that shouldn't dual-index into legacy typed indexes must be gated here and via `EventIngestionTypeAgnosticDoc.dual_index_public_pdfs` in `domain/event.py`.
- `adaptors/to_type_agnostic_doc.py` — `flatten_type_agnostic_document` and `aggregate_type_agnostic_document` map EVERY model field by hand. Any new field on a `DocumentMetadata*` mixin must be added to BOTH functions or it silently won't round-trip.

Scheme resolution from an S3 event is automatic: `externals/sqs.py __parse_event_from_s3_key` does `IngestionScheme(path_parts[1])` for `type_agnostic/{scheme}/...` keys, so no forward-map entry is needed for a v2-native scheme (the `EVENT_INGESTION_SCHEME_FORWARD_CONFIG_MAP` is only for typed v1 sources).

Terraform:
- `terraform/document_ingestion_infra/ingestion_scheme.tf` — add a `module "document_ingestion_scheme__<name>"` block (partition + component_templates). New schemes go in the child module invocation here, never the top-level `terraform/` root.
- Component-template JSON under `document_ingestion_infra/static/component_templates/mappings/` — mappings are `"dynamic": "strict"`, so any new `_source` field MUST be added to a composed component template or ES rejects the doc.

`create_aliases` iterates `INGESTION_CONFIG_MAP` (typed v1), not the scheme map — no change needed there. `reapply_index_schema`/`reopen_indexes` operate by `es_indexes_pattern` and pick up new schemes automatically.
