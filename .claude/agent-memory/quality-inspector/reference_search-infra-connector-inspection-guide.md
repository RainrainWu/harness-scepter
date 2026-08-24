---
name: search-infra-connector-inspection-guide
description: Inspection guide for search-infra-connector — what you cannot run locally, what pre-commit auto-fixes behind your back, the recurring silent-write and signature-drift trap families, ruff/pyrefly blind spots, and the tenant/partition invariants. Load whenever reviewing this repo.
metadata:
  type: reference
  repo: search-infra-connector
---

# search-infra-connector inspection guide

Durable patterns only. Per-ticket history is purged periodically — `git log` this file for an audit trail.

## What you can and cannot run

- **`make pre-commit` runs `--all-files` locally** (Makefile branches on `ifdef CI`), so ruff auto-fixes files outside the diff under review. `git status` afterwards and revert out-of-scope changes, or scope directly: `uv run --active pre-commit run --files <paths>`.
- **`make test` needs live AWS.** `tests/conftest.py` transitively imports `src/config.py`, whose module-level `DEFAULT_CONFIG = ConfigGateway()` fetches SSM at import. Bare `uv run pytest` fails `NoRegionError`. The set of files whose import chain avoids `config.py` shrinks over time, so never claim tree-wide `--collect-only` as verification.
- **`make test-integration` cannot run outside CI** — `ifdef CI`-gated, and ES is reachable only inside the AWS VPC. Say integration tests are unexercised rather than implying coverage.
- **Fresh worktrees need `make uv-sync` before `make pre-commit`**, or the `pyrefly` hook fails to spawn.
- **Worktrees under `.implement-issue-worktrees/` have no `CLAUDE.md`** (gitignored). Read the equivalent path in the main checkout.
- **`xdist_group(...)` markers are inert** — nothing passes `-n`/`--dist`. See [[xdist-group-markers-are-inert]].

## The silent-write trap family (this repo's signature failure mode)

All share the shape: *the operation reports success while writing nothing or the wrong thing.*

- **`model_dump(include=fields)` filters by python field name, not ES alias.** An unknown name — or the alias itself (`"@timestamp"` for `timestamp`) — silently returns `{}`, and ES accepts `"doc": {}` as a valid no-op. Security-relevant when the field is `permission_group_ids`: the caller believes permissions were revoked. Check `fields` is validated against `model_fields`.
- **Three parallel ES mutation entry points don't share wiring.** `index_document_type_agnostic`, `update_document_type_agnostic`, `del_document_type_agnostic` each build bulk actions independently — no shared helper stamps scheme-specific fields (`routing`) or guards. When a diff adds a scheme-conditional field to one, check the other two.
- **Two-branch enum dispatch with an implicit `else`** silently mis-routes a future third member. Ask for explicit `elif` + `else: raise` on any closed 2-member enum that might grow.
- **Renaming an exception class orphans sibling `except` sites, and mocked tests cannot catch it.** Unit tests mock the *port* and set `side_effect` by hand, so a green `make test` gives zero signal. Grep `except <OldName>` across `src/`, not just `tests/`. Flag Critical.
- **Tagging is not gated on the thing it claims.** `__tag_type_agnostic_document` writes `last_inferred_at` unconditionally, and `group_events_by_path` routes on that tag — so any caller that tags before inferring sends the document down the INDEX path permanently un-embedded. Confirmed live in prod (`standardize_typed_documents`). Check every new tag-write for whether a routing decision reads it.

## Lint / type-checker blind spots

- **E501 on one-line docstrings recurs.** Trimming to one line easily exceeds 88 chars and `ruff-format` does not wrap prose. Prefer shorter wording; a targeted `# noqa: E501` is accepted here.
- **Ruff's E501 exempts single-unsplittable-token lines**, so `grep -nE '.{89,}'` is not a pre-commit proxy — confirm against a real `ruff check`.
- **pyrefly does not enforce `extra="forbid"` parity** (checked at the pinned 1.1.1): it flags missing required args but accepts unknown extra kwargs, which `pydantic.mypy`'s `init_forbid_extra` caught. See [[pyrefly-pydantic-parity]].
- **The pre-commit type-check hook's venv lacks `opentelemetry-*`**, so `span.attributes[...]` types as `Any` and the Optional-indexing error never fires. Reproduce with `uv run --active` against the real `.venv`.
- **Port/adapter default drift is accepted** — don't flag it alone.

## Domain invariants

- **Tenancy is subclass-per-scheme, not a field.** Base classes have no `tenant_id` attribute at all, so `scheme.is_tenant` then `document.tenant_id` `AttributeError`s on a base instance — dispatch on `isinstance`/`class_model` identity. Casts are safe only because the S3 load path validates against `INGESTION_SCHEME_CONFIG_MAP[scheme].class_model`; flag casts that bypass it.
- **`tenant_id` is mapped `constant_keyword`** — a per-index invariant, not a per-document field. Routing assertions in tests must pass `pre_filter_shard_size=1`; the default 128 skips the can_match phase so `_shards.skipped` silently stays 0.
- **`document_ingestion_scheme` resource naming is entirely `scheme_name`-derived.** `var.partition` never appears in a resource name — a partition flip is processor-content-only. See [[time-partition-module]].
- **Destructive-adjacent indices APIs reject wildcards.** `action.destructive_requires_name` defaults true and covers open/close; `expand_wildcards` defaults to `open`, so a pattern skips the closed indices you're recovering. Pass concrete names. Flag multi-step recovery sequences sharing one broad `try/except`.
- **`reopen_indexes` writes the *entire* `template.settings_analysis` block** (close → `put_settings` → open), not a narrow per-filter patch, so a test helper doing the same mirrors production rather than adding risk. `settings_analysis` is a plain computed property, so it carries whatever keys the template defines.
- **`indices.close`/`open` are idempotent no-ops** on already-closed/open indices — double-restore teardown paths are safe by construction.

## Inference design (DOCS-1156 shape, with known defects)

- **No wall-clock budget.** A round ends on `INFER_MAX_BATCHES_PER_ROUND=6` attempted batches or `INFER_MAX_API_FAILURES_PER_ROUND=3` accumulated failures. Do not reintroduce a time-based terminator.
- **Partial write-back without tagging.** A round embedding ≥1 new chunk writes partial embeddings to S3 *without* tagging and acks; that write emits a fresh S3 event which redrives the remainder. A zero-progress round skips write-back and raises `DocumentInferenceError` after the loop so siblings persist first. Tagging happens only once `has_complete_embeddings`.
- **`has_complete_embeddings`, `embedded_chunk_count`, `text_hash` are plain `@property`, never `@computed_field`** — deliberately kept out of `model_dump`. An invariant test guards this.
- **Retries are delegated to the ES client**; no error-message parsing. See [[es-inference-client]] for why `retry_on_status` cannot see a wrapped inner status.
- **⚠ The visibility-timeout headroom no longer holds on three of four queues.** Worst case per message is `INFER_MAX_BATCHES_PER_ROUND × INFER_REQUEST_TIMEOUT_SEC × (INFER_MAX_RETRIES + 1)` = `6 × 180 × 3` = **3240s**. Only `elasticsearch_ingestion-queue` has `visibility_timeout_seconds = 3600`; `instant`, `prioritized` and `backfill` are all **601** (added later, DOCS-1185). A long round on those tiers can exceed visibility and get redelivered mid-flight — two workers writing the same S3 key with no conditional put. Re-derive the bound whenever any constant or queue is retuned.
- **⚠ Two confirmed defects, do not treat this design as settled:** batches are sliced by count with no byte cap, so a batch of large chunks is rejected wholesale with HTTP 400 and stalls the document; and `__get_embeddings_via_inference` (experiment/test schemes) sends the full `text_by_hash` with no filter for already-embedded chunks, so those rounds never advance past the per-round cap. Both are live.
- **Open gap:** `S3GatewayV2`'s `put_object` has no explicit botocore `Config`, so its worst case is unbounded by anything this repo pins.

## ES security-privilege mapping

A 403 fails fast at the first unauthorized action, so a second gap behind a single-line role fix produces another red CI cycle — check every action on the code path.

- **Index `manage`** is a superset of index `monitor` plus index admin: it covers `indices.close/open/put_settings/put_mapping/get/get_settings` and `cat.indices` for the named indices.
- **Cluster `monitor`** covers `cluster.health` and the `cluster:monitor/state` action `cat.indices` triggers internally. It is the narrowest of the three privileges (`monitor`/`manage`/`all`) that grant it — Elastic's own 403 messages list exactly that set.
- **Cluster `manage_index_templates`** is required for `indices.simulate_template`.
- Kibana's Stack Management → Index Management surfaces from the underlying ES privileges, not a distinct Kibana feature privilege, so no Kibana-side grant is needed once the ES side is right.

## House method

- **Verify library behaviour against the installed source** under `.venv/lib/python3.14/site-packages/`, not the PR description — `inspect.signature`/`getsource` settles retry and timeout claims in ~3 calls.
- **Mirrored Terraform/Python constants have no enforcing check.** The dangerous direction is Python assuming a *larger* budget than Terraform's real value.
- **A documented in-flight PR's design is not on `main`.** Check the file content on the branch under review before calling a mismatch a regression.
