---
name: time-partition-module
description: How the document_ingestion_scheme partition variable behaves — yearly/monthly share yyyy.MM.dd naming (collision), routing is pipeline-only, and a partition flip needs no Python/data migration
metadata:
  type: reference
  repo: search-infra-connector
---

The `partition` var on `terraform/document_ingestion_scheme` (`yearly|monthly|tenant|none`) only selects which ingest-pipeline `_index`-rewrite processor gets composed. It is invoked per scheme from `terraform/document_ingestion_infra/ingestion_scheme.tf`.

## Time-partition routing is pipeline-only — zero Python coupling
Python writes every type-agnostic doc to the proxy index `type_agnostic-<scheme>-proxy` (`src/externals/elasticsearch.py`, `es_proxy_index_name`). The proxy's `default_pipeline` = `type_agnostic-<scheme>` does the date `_index` rewrite. Reads go through alias `type_agnostic-<scheme>-alias` (pattern `type_agnostic-<scheme>-*`), which unions whatever backing indices exist. So flipping yearly↔monthly needs NO Python/config/test change — all `partition` references in `src/` are the unrelated *tenant* axis (`is_tenant`).

## yearly vs monthly share the exact same name format
Both use `index_name_format = "yyyy.MM.dd"`; only `date_rounding` differs (`y` vs `M`). Consequence: the January monthly index name equals the current-year yearly index name (both `YYYY.01.01`). Flipping yearly→monthly therefore needs NO reindex for correctness — the alias unions old yearly + new monthly indices, queries filter on the `@timestamp` field value (not index names), and Jan docs keep landing in the collision index. Any physical redistribution is optional and duplication-prone (the Jan slice).

## What a yearly→monthly flip diffs in `terraform plan`
Only, for that scheme instance: `monthly_date_index_name[0]` created, `yearly_date_index_name[0]` destroyed, ingest pipeline `type_agnostic-<scheme>` updated in place. Proxy/template/alias/ILM names are `scheme_name`-derived, unchanged. Index template `settings` is byte-identical because `es_indexes.tf` guards `parse_origination_date` with `contains(["monthly","yearly"], var.partition)` (true for both). ILM (`es_ilm.tf`) is hot→warm@31d with no rollover, so writing into an already-warm collision index is safe. See [[ingestion-schemes]].
