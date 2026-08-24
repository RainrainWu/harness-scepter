---
name: time-partition-module
description: The document_ingestion_scheme partition variable is ingest-pipeline-only with zero Python coupling, and yearly/monthly share yyyy.MM.dd naming — so a partition flip needs no code or data migration.
metadata:
  type: reference
  repo: search-infra-connector
---

`partition` (`yearly|monthly|tenant|none`) only selects which ingest-pipeline `_index`-rewrite processor gets composed. Invoked per scheme from `document_ingestion_infra/ingestion_scheme.tf`.

**Routing is pipeline-only.** Python writes every type-agnostic doc to the proxy index `type_agnostic-<scheme>-proxy`; the proxy's `default_pipeline` does the date `_index` rewrite; reads go through the `type_agnostic-<scheme>-alias`, which unions whatever backing indices exist. So flipping yearly↔monthly needs no Python, config or test change — every `partition` reference in `src/` is the unrelated *tenant* axis.

**Yearly and monthly share the same name format.** Both use `index_name_format = "yyyy.MM.dd"`; only `date_rounding` differs (`y` vs `M`). So the January monthly index name equals the current-year yearly name (both `YYYY.01.01`). A yearly→monthly flip therefore needs no reindex: the alias unions old and new, queries filter on the `@timestamp` field rather than index names, and January docs keep landing in the collision index. Physical redistribution is optional and duplication-prone.

**What the flip diffs in `terraform plan`**, for that scheme only: `monthly_date_index_name[0]` created, `yearly_date_index_name[0]` destroyed, ingest pipeline updated in place. Proxy, template, alias and ILM names are all `scheme_name`-derived and unchanged. Index template `settings` is byte-identical because `es_indexes.tf` guards `parse_origination_date` with `contains(["monthly","yearly"], var.partition)`, true for both. ILM is hot→warm with no rollover, so writing into an already-warm collision index is safe.
