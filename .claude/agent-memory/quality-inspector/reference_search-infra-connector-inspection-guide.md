---
name: search-infra-connector-inspection-guide
description: Inspection guide for search-infra-connector — what you cannot run (make test/test-integration need AWS/VPC), what auto-fixes behind your back (pre-commit --all-files), the repo's recurring silent-write and signature-drift trap families, ruff/pyrefly blind spots, tenant/partition invariants, and the settled DOCS-1156 inference design. Load whenever reviewing this repo.
metadata:
  type: reference
  repo: search-infra-connector
---

# search-infra-connector inspection guide

Durable patterns only. Per-ticket verification history was purged 2026-08-14 — check `git log` on this file if you need an audit trail.

## What you can and cannot run

- **`make pre-commit` runs `--all-files` locally** (Makefile branches on `ifdef CI`), so `ruff-check`/`ruff-format` auto-fix files outside the diff under review. Always `git status` afterwards and revert out-of-scope changes before reporting, or scope directly: `uv run --active pre-commit run --files <paths>`.
- **`make test` needs `nine aws exec`.** `tests/conftest.py` transitively imports `src/config.py`, whose module-level `DEFAULT_CONFIG = ConfigGateway()` fetches real SSM at import — so *every* pytest run needs live AWS. Bare `uv run pytest` fails `NoRegionError`. `--collect-only` only works for files whose import chain avoids `config.py`, and that set **shrinks over time** as layering exceptions accumulate (`domain/event.py` joined the AWS-needing set at DOCS-1117). Never claim tree-wide collect-only as verification; hand the exact command to Rain.
- **`make test-integration` cannot run outside CI at all** — `ifdef CI`-gated, and ES is reachable only inside the AWS VPC. Integration tests are unexercised until CI runs them; say so rather than implying coverage.
- **Fresh worktrees need `make uv-sync` before `make pre-commit`** or the `pyrefly` hook fails to spawn (missing dev deps in the hook venv).
- **Worktrees under `.implement-issue-worktrees/` have no `CLAUDE.md`** (gitignored, so absent from fresh checkouts). Read the equivalent path in the main `search-infra-connector/` checkout instead.
- **`xdist_group(...)` markers are inert here** — `pytest-xdist` is a declared dependency but nothing passes `-n`/`--dist` (re-verified 2026-08-14 across `Makefile`, all workflows, `pyproject` addopts). They document grouping intent; serial execution plus each test's own baseline restore is what actually prevents races. Do not accept "these markers are load-bearing serialization" — that claim has been made and is wrong, and it inflates their weight when judging test-isolation designs.

## The silent-write trap family (this repo's signature failure mode)

Recurs in new forms roughly every other ticket. All share the shape: *the operation reports success while writing nothing or the wrong thing.*

- **`TypeAgnosticDocumentFlat.model_dump(include=fields)` filters by python field name, not ES alias.** An unknown name — or the alias itself (`"@timestamp"` instead of `timestamp`) — silently returns `{}`, no exception. ES accepts an empty `"doc": {}` as a valid no-op, so a partial-update path reports success having done nothing. Security-relevant when the field is `permission_group_ids`: a caller believes permissions were revoked when they weren't. Check whether `fields` is validated against `model_fields`, or an empty per-item dump detected, before treating the call as done.
- **Three parallel ES mutation entry points don't share wiring.** `index_document_type_agnostic`, `update_document_type_agnostic`, `del_document_type_agnostic` each build bulk actions independently — no shared helper stamps scheme-specific fields (ES `routing`) or invariant guards. Historically a tenant-routing field or `raise_on_error` was added to one and missed on the others. When a diff adds a scheme-conditional field to one, check the other two; don't accept "the ticket only asked about indexing" as proof of scope.
- **Two-branch enum dispatch with an implicit `else`.** `if x is EnumA: ... else: <treat as EnumB>` silently mis-routes a future third member instead of raising. Ask for an explicit `elif` + `else: raise` whenever a closed 2-member enum might grow.
- **Renaming an exception class orphans sibling `except` sites, and mocked tests cannot catch it.** Confirmed real regression: renaming a raise site left two `except <OldError>` catch sites silently non-matching. Unit tests mock the *port* and set `side_effect` by hand, so they're decoupled from what the concrete adapter actually raises — a green `make test` gives zero signal. Grep `except <OldName>` across `src/`, not just `tests/`. Flag as Critical.

## Lint / type-checker blind spots

- **E501 on one-line docstrings is a recurring hit** (three-plus tickets). Trimming a docstring to satisfy the one-line rule easily exceeds 88 chars, and `ruff-format` does not wrap prose. Prefer shortening wording; a targeted `# noqa: E501` on the docstring line is an established accepted alternative here.
- **Ruff's E501 exempts single-unsplittable-token lines.** A 92-char dotted mock-assertion chain does *not* trigger it (no whitespace to split on). So `grep -nE '.{89,}'` is **not** a pre-commit proxy — confirm against a real `ruff check` run before reporting a hit.
- **pyrefly does not enforce `extra="forbid"` parity.** It flags missing required args but silently accepts unknown extra kwargs — exactly what the old `pydantic.mypy` `init_forbid_extra` caught. Any model relying on that for typo protection, without `extra="forbid"` on the model itself, has lost static protection. Verify empirically with a synthetic `Model(x=1, bogus=2)` under `uv run --active pyrefly check`; don't accept "pyrefly gives parity for free".
- **The pre-commit type-check hook's venv lacks `opentelemetry-*`**, so `span.attributes[...]` types as `Any` there and the Optional-indexing error never fires. Reproduce with `uv run --active` against the real `.venv`. A clean `make pre-commit` does not imply this pattern type-checks.
- **Port/adapter default drift is accepted — don't flag it alone.** Abstract ports declare tuning knobs with no defaults; the concrete adapter supplies them; callers omit them. Only flag when a use-case wrapper genuinely needs to expose a knob and can't.

## Domain invariants

- **Tenancy is subclass-per-scheme, not a field.** `TypeAgnosticDocumentTenant` / `TypeAgnosticDocumentFlatTenant` declare a required `tenant_id`; the base classes have **no `tenant_id` attribute at all**. Code doing `scheme.is_tenant` then reading `document.tenant_id` will `AttributeError` on a base instance — dispatch on `isinstance`/`class_model` identity instead. Any `cast` to a tenant type is safe only because the S3 load path validates against `INGESTION_SCHEME_CONFIG_MAP[scheme].class_model`; flag casts that bypass that.
- **`tenant_id` is mapped `constant_keyword`** — one backing index per tenant behind a shared alias, a per-index invariant, not a per-document field. Routing assertions in tests **must** pass `pre_filter_shard_size=1`; ES's default 128 skips the can_match phase entirely so `_shards.skipped` silently stays 0 (a false-negative trap, not a perf knob).
- **`document_ingestion_scheme` resource naming is entirely `scheme_name`-derived.** `var.partition` never appears in any resource name — it only selects which ingest-pipeline routing processor is composed. So a partition flip is processor-content-only: no renames, no data migration, in-place pipeline update. Monthly and yearly share `yyyy.MM.dd` naming (January collides), and routing lives wholly in the pipeline, so no Python couples to it.
- **Destructive-adjacent indices APIs reject wildcards.** `action.destructive_requires_name` defaults true and covers open/close as well as delete; `expand_wildcards` defaults to `open`, so a pattern would skip the closed indices you're trying to recover anyway. Always pass concrete index names. Also flag multi-step recovery sequences sharing one broad `try/except` — a failure in step 1 silently skips steps 2-3.

## DOCS-1156 inference design (settled — do not re-litigate)

The design churned across eight rounds; only this final shape is current. Earlier memory describing wall-clock budgets was wrong by the end and has been purged.

- **No wall-clock budget anywhere.** `INFER_PASS_BUDGET_SEC`, `INFER_ROUND_BUDGET_SEC`, `WORST_CASE_BATCH_SEC` and the per-model chunk-cap derivation were all deleted. A round ends on **`INFER_MAX_BATCHES_PER_ROUND=6`** attempted batches plus **`INFER_MAX_API_FAILURES_PER_ROUND=3`** accumulated failures. Do not reintroduce a time-based terminator.
- **Partial write-back without tagging.** A round embedding ≥1 new chunk writes partial embeddings to S3 *without* tagging `last_inferred_at` and acks; the write emits a fresh S3 event that redrives the remainder. A **zero-progress** round skips write-back and raises `DocumentInferenceError`, deferred until after the loop so siblings persist first. Tagging happens only once `has_complete_embeddings`.
- **`has_complete_embeddings`, `embedded_chunk_count`, `text_hash` are plain `@property`, never `@computed_field`** — deliberately kept out of `model_dump` so they never reach persisted S3/ES payloads. An invariant test guards this.
- **Retries are delegated to the ES client**; no error-message parsing. `retry_on_status` sees only the outer transport status, so the motivating failure (a 400 wrapping a 502) is intentionally *not* retried in-process — resilience comes from the round/redrive architecture. The batch handler catches `(ApiError, TransportError)`; those are **siblings**, so catching only `ApiError` lets a `ConnectionTimeout` escape.
- Terraform: `visibility_timeout_seconds=3600`, `maxReceiveCount=3`. Worst case `6 × 180s × (2+1) = 3240s` plus ~100s overhead, ~7% margin under the ceiling. Re-derive `batches × timeout × (retries+1)` if any of those constants is retuned independently.
- **Two residual gaps, open and out of scope:** `S3GatewayV2`'s `put_object` has no explicit botocore `Config`, so its worst case is unbounded by anything this repo pins; and `__infer_with_chunk_reuse`'s existing-doc search catches only `DocumentSearchError`, letting `ApiError`/`TransportError` escape past the zero-progress guard.
- **Round 9 nested a `request.param`-driven `TypeAgnosticDocumentChunk` fixture (`type_agnostic_document_chunks`) into `type_agnostic_document`, on domain tests only** — confirmed clean: `pre-commit` all-green, `make test` 214 passed/7 deselected (unchanged). The guard is `if type_agnostic_document_chunks: data["chunks"] = ...` — an empty-tuple-falsy check, not an unconditional assignment — so an unparametrized document's `chunks` still resolves to the model's own `None` default rather than a fixture-supplied `()`. This is the general technique worth reusing: when composing a new indirect-parametrizable sub-fixture into an existing one, check whether the sub-fixture's "no param" sentinel (`()`, `[]`, `""`) is falsy-guarded before assignment, or it will silently override the model's real default for every unparametrized consumer.

## House method

- **Verify library behaviour against the installed source**, not the PR description: `inspect.signature` / `inspect.getsource` under `.venv/lib/python3.14/site-packages/`. This has repeatedly settled retry-count and timeout-scoping claims definitively in ~3 calls. `.options(...)` returns a new client sharing the transport (per-call scoped, never leaks); `helpers.bulk` takes `request_timeout` directly, which is why bulk sites don't use `.options()`.
- **Mirrored Terraform/Python constants have no enforcing check.** Nothing ties a Python budget constant to the `.tf` literal it mirrors. The dangerous direction is Python assuming a *larger* budget than Terraform's real value (overrun → redelivery → two workers writing the same S3 key with no conditional-put).
- **A documented in-flight PR's design is not on `main`.** Check the actual file content on the branch under review before treating a mismatch as a regression.
