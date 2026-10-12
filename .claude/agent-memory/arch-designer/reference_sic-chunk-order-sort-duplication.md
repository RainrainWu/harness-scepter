---
name: sic-chunk-order-sort-duplication
description: In search-infra-connector the chunk-order sort (chunk_idx, page_number, text_hash) lives in a Python helper and, separately, in a Terraform-managed ES search template consumed by chat-retrieval, so changing one silently leaves the other behind.
metadata:
  type: reference
  repo: search-infra-connector
---

The "read every chunk of a document in order" sort exists in **two** places that nothing links
(verified origin/main 2026-10-12):

1. `src/externals/elasticsearch.py` — `__build_sort_key` (`chunk_idx`, `page_number`, each
   `missing: _last`, `unmapped_type: integer`), extended at its call sites with `text_hash` and
   `_shard_doc` under PIT. The legacy typed path's separate inline copy is gone.
2. `terraform/document_ingestion_infra/static/search_templates/type_agnostic/get_chunks_by_document_uuid.json`
   — a server-side ES search template with the same keys, consumed by **other services**
   (chat-retrieval), not by this repo's code. Terraform-managed, so changing it is an IaC change
   deployed by the `document_ingestion_infra` root, not a code deploy.

Backing field types across the type-agnostic component templates and the legacy
`public_pdfs`/`private_pdfs` index templates: `chunk_idx` and `page_number` are `integer`,
`text_hash` is `keyword`.

**How to apply:** any change to chunk-ordering semantics (tiebreakers, `missing`, a mapped type) is a
two-site change spanning a code deploy and a Terraform apply.
