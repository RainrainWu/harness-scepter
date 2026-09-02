---
name: rtv-1215-siglip2-scheme-decisions
description: RTV-1215 (siglip2 image ingestion scheme) settled design decisions and the non-obvious planning findings behind them
metadata: 
  node_type: memory
  type: project
  repo: search-infra-connector
  originSessionId: 3c37840e-15ab-45af-942a-01476484160d
  modified: 2026-08-25T09:59:03.231Z
---

RTV-1215 creates the `experiment_image_embedding_siglip2` ingestion scheme. Planned 2026-08-24, unblocked and started 2026-08-25.

**Settled with Rain (2026-08-25):**
- **Scope: index infrastructure only, no ingestion logic** — no domain models, no `INGESTION_SCHEME_CONFIG_MAP` entry, no adaptor dispatch. This also defers the `image_id` per-chunk-vs-per-document question, since nothing in Python touches the shape yet.
- **`image_embedding`: `dims: 1152`** — `siglip2-so400m-patch14-*`. The ticket's "1025" was a typo; no SigLIP2 checkpoint emits that width.
- **`similarity: dot_product`** — the producer L2-normalises. Elasticsearch raises a hard index-time error on non-unit vectors, so this is a standing producer contract.
- `vlm_description` maps as `text` only; both envs, no `count` gate (PR #337 precedent); not added to `seed_experiment_schemes.json`.

**Findings worth keeping:**
- **PR #337 is a precedent for registration, not shape.** It was pure string-swapping across 11 files. RTV-1215's template list omits what `DocumentEmbeddingJinaV3.text` (a required field) needs, and with `dynamic: strict` everywhere, reusing `TypeAgnosticDocumentFlat` would fail on the first bulk action. New domain models are unavoidable *if* ingestion logic is ever added.
- **"Mimic `last_inferred_at`" needs no code.** That S3 tag is a pure boolean gate in `group_events_by_path` — its value is never read as data, and embeddings already travel in the object body.
- **Clobber hazard the ticket misses:** `PutObject` and `PutObjectTagging` raise two EventBridge events. The untagged first event routes to the infer path, and because `is_experiment` skips the replication wait, JINA_V3 runs and overwrites the supplied image embedding. Producer must PUT with the `x-amz-tagging` header so the object is born tagged.
- Adding the image template to `component_templates_primary` would push a dense_vector mapping into `type_agnostic-primary-*` in **prod** on the next deploy — mappings can't be removed without a reindex. Use a separate `component_templates_image` list.
- `.pre-commit-config.yaml` excludes `terraform/document_ingestion_infra/static/` from `check-json`, so a malformed mapping file is NOT caught by `make pre-commit` — it fails at `terraform plan`.
- `terraform/es_roles.tf` is a **separate legacy top-level root** with its own deploy workflow, so read-role changes are a second apply.
