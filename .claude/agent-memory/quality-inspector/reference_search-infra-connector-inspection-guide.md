---
name: search-infra-connector-inspection-guide
description: Consolidated inspection guide for search-infra-connector — runtime gotchas (make pre-commit --all-files scope, make test needing AWS creds) and code-pattern signals (accepted abstract-port/adapter default drift, TypeAgnosticDocumentFlat.model_dump silent-drop trap, ElasticsearchGatewayV2's three unshared mutation entry points, SingletonBase re-init behavior, OTel ReadableSpan.attributes Optional-indexing mypy trap). Load whenever reviewing this repo.
metadata:
  type: reference
  repo: search-infra-connector
---

# search-infra-connector inspection guide

Bundle of quirks you need every time you review this repo. Split into runtime gotchas (things you must do differently) and code-pattern signals (things to flag or not-flag).

## Runtime gotchas

### `make pre-commit` runs `--all-files` locally

The Makefile branches on `ifdef CI`: sets `PRECOMMIT_FILES=--all-files` locally, `--files <changed>` in CI. Running `make pre-commit` on a worktree can therefore auto-fix (via `ruff-check`/`ruff-format`) formatting in files that are NOT part of the change under review — they show up as unstaged modifications afterward.

**How to apply:** always `git status` / `git diff` after `make pre-commit`. Revert changes outside the reviewed diff (`git checkout -- <file>`) before reporting pass/fail, and instead scope directly: `uv run --active pre-commit run --files <path1> <path2>`.

### `make test` requires `nine aws exec`

`tests/conftest.py` transitively imports `src/config.py`, whose module-level `DEFAULT_CONFIG = ConfigGateway()` fetches real SSM parameters at import time — so every pytest run (even ones touching only `tests/externals/test_sqs.py`) needs live AWS SSM. The Makefile handles this with `RUN_WITH_STAGING_AWS=nine aws exec -a staging --role power-access --`.

`nine aws exec` falls under the workspace's "never directly execute AWS CLI / cloud-resource commands" constraint ([general-instructions-and-constraints.md](/Users/rainwu/Repositories/9fin/claude-workspace/.claude/rules/general-instructions-and-constraints.md)). As inspector you **cannot** run `make test` / `make test-integration` yourself — bare `uv run pytest tests/...` fails with `Unable to locate credentials` / `NoRegionError`.

**How to apply:** run `make pre-commit`, `uv run pytest --collect-only`, or targeted mypy checks yourself. For `make test` / `make test-integration`, present the exact command to Rain and ask him to run it — never attempt or report a false FAIL.

## Code-pattern signals

### Port/adapter default drift is accepted — don't flag it

Pattern (`src/use_cases/behaviors.py`, `src/externals/elasticsearch.py`, e.g. `index_document_type_agnostic`, `update_document_type_agnostic_fields`): abstract `DocumentsIndexer` port declares tuning-knob params (`bulk_actions_num`, `refresh`, `retry_on_conflict`, `dual_indexing`) with **no defaults**; the concrete `ElasticsearchGatewayV2` adapter supplies them; use-case callers omit them.

This *should* be a `call-arg` mypy error (isolated repro confirms it) but `make pre-commit`'s per-file mypy hook doesn't catch cross-module abstract-method signature drift. Runtime works because Python dispatches to the concrete subclass. The repo's mypy CI *does not* prove this pattern is type-safe — it just isn't checked.

**How to apply:** don't flag the required-vs-default signature mismatch alone as a bug — it's consistent with existing code. *Do* flag if the use-case wrapper needs to expose one of those tuning knobs (e.g. a caller wanting `refresh="false"` for a bulk backfill) and currently can't because the wrapper hardcodes reliance on the adapter default with no passthrough.

### `TypeAgnosticDocumentFlat.model_dump(include={...})` silently drops unknown fields

`domain/type_agnostic_doc.py`'s `TypeAgnosticDocumentFlat.model_dump(by_alias=True, include=fields, exclude_none=True)` filters by **python field name**, not ES alias. Direct pydantic 2.13.3 test: passing an unknown field name, or the ES alias itself (`"@timestamp"` instead of the python name `"timestamp"`), both silently return `{}` — no `KeyError`/`ValueError`.

**Why this matters:** any partial-update path (e.g. `ElasticsearchGatewayV2.update_document_type_agnostic_fields`, added for DOCS-1049) that builds bulk `"doc": {...}` from a caller-supplied `fields: frozenset[str]` has a silent-failure trap: a typo'd or alias-confused field name produces `"doc": {}` — Elasticsearch accepts this as a valid no-op, so the whole operation reports success while doing nothing. For security-relevant fields (e.g. `permission_group_ids`), a caller could believe permissions were revoked when they weren't, with no error surfaced.

**How to apply:** when reviewing partial-update or PATCH-style code against Pydantic models with `include=`, check whether the code validates `fields` against `model_fields` (or detects an empty per-item `model_dump()` result) before treating the call as done. If it doesn't, flag it as a real correctness/observability gap.

### Pre-commit / tooling config gotchas

- **Bare `"C"` in `[tool.ruff.lint] select`** (as of DOCS-1062, `pyproject.toml`) is a prefix match that already pulls in **both** `C4` (flake8-comprehensions) and `C90` (mccabe, i.e. `C901`) — confirmed empirically with `ruff check --isolated --select C` against a synthetic 12-branch function (flagged `C901`). So adding an explicit `[tool.ruff.lint.mccabe] max-complexity = N` does **not** newly enable the cyclomatic-complexity gate if `select` already contains bare `"C"` — it only pins the threshold value (ruff's own unconfigured default is already 10). Don't assume a PR that only adds the `mccabe` table is "introducing" ruff complexity enforcement; check whether `"C"` or `"C90"` was already in `select` first.
### `ElasticsearchGatewayV2` has three parallel mutation entry points that don't share invariant/routing wiring

`index_document_type_agnostic`, `update_document_type_agnostic`, and `del_document_type_agnostic` (`src/externals/elasticsearch.py`) each build their own bulk action dicts independently — there's no shared helper that stamps scheme-specific fields (e.g. ES custom `routing`) or invariant checks (e.g. a `document.validate_*(scheme)` guard) across all three. Confirmed via DOCS-1059 (tenant partitioning): the fail-fast `tenant_id`/scheme validator and the `"routing": document.tenant_id` bulk-action key were both added only to `index_document_type_agnostic`; `update_document_type_agnostic`'s update actions and `del_document_type_agnostic`'s (`__get_delete_actions`) delete actions got neither. Currently low-risk in practice only because the module's proxy index and (so far) all per-tenant backing indices are single-shard — ES routing is a no-op when there's exactly one shard. If per-tenant index sharding ever changes, unrouted update/delete bulk actions for tenant docs would become a **silent no-op** (ES computes the wrong shard from `_id` hash instead of `routing`, no error raised) — the same class of trap as the `TypeAgnosticDocumentFlat.model_dump` silent-drop below.

**Update (DOCS-1103, confirmed):** the same three-entry-point asymmetry recurred for `raise_on_error`. `__send_bulk_actions` (the index path, called from `index_document`/`index_document_type_agnostic`) and `__index_chunks` (V1 vector-ingestion path) both correctly use `raise_on_error=True` + a `BulkIndexError` handler that logs a `Counter`-based `error_types` histogram and re-raises as a domain exception. `__del_document`'s bulk delete (the third entry point, `del_document_type_agnostic`) was left at `raise_on_error=False` with **no comment** explaining the exclusion — a per-item chunk-delete failure still returns HTTP 200 and is silently swallowed (the `except ApiError` there only catches transport-level errors, never per-item ones, since `raise_on_error=False` means the client never raises `BulkIndexError` at all). This exclusion was deliberate/in-scope per the DOCS-1103 plan (ticket was about *indexing* failures specifically), so not a blocker, but flag it as a should-fix follow-up ticket candidate and note the missing "why not delete too" comment whenever `__del_document` is touched again.

**How to apply:** whenever a change adds a scheme-conditional invariant or ES bulk-action field to one of these three methods, check whether the other two need the same treatment. Don't treat "ticket only asked about the bulk index API call" as proof the others are out of scope — flag the asymmetry as a should-fix/follow-up even if the current single-shard topology means it isn't an active bug yet.

- **`complexipy` does not self-manage its own cache-dir `.gitignore`** the way `mypy`/`pytest`/`ruff` do — those three each drop a `.gitignore` (containing `*`) *inside* their own `.mypy_cache/`, `.pytest_cache/`, `.ruff_cache/` directories, so the project's top-level `.gitignore` never needs an entry for them (verify via `git check-ignore -v <dir>/` — it'll resolve to the nested file, not the root `.gitignore`). `.complexipy_cache/` has no such nested file, so after `make pre-commit` runs once it shows up as a genuine **untracked** directory in `git status` (not "Ignored files"). Any repo adding the `complexipy` pre-commit hook needs a `.complexipy_cache/` (or `.complexipy_cache*`) line added to the root `.gitignore`, or the cache risks getting swept into a future `git add -A` / `git add .`.

### `src/externals/s3.py` (`S3GatewayV2`) has zero unit test coverage

As of DOCS-1059, there is no `tests/externals/test_s3.py` at all — `find tests -iname '*s3*'` returns nothing. Any change to `S3GatewayV2` (e.g. `__get_type_agnostic_document`'s scheme-conditional `model_validate_json` dispatch between `TypeAgnosticDocument` and a tenant subclass) ships with no test asserting its behavior, purely on the strength of `elasticsearch.py`/`adaptors` tests exercising the same domain models downstream.

**How to apply:** when a diff touches `src/externals/s3.py` and isn't accompanied by a new/updated test in a `tests/externals/test_s3.py` that doesn't yet exist, flag as a should-fix coverage gap rather than assuming "someone else's tests cover it" — nothing in the suite currently imports `S3GatewayV2` directly.

### Tenant-partitioning pattern: subclass-per-scheme, not a field + validator

DOCS-1059 (after refinement) replaced an optional `tenant_id: StrictStr | None` field on the shared `DocumentMetadataPermission` mixin (guarded by an imperative `document.validate_tenant_id_for_scheme(scheme)` call at each ES write site) with two dedicated subclasses — `TypeAgnosticDocumentTenant(TypeAgnosticDocument)` and `TypeAgnosticDocumentFlatTenant(TypeAgnosticDocumentFlat)` — each declaring a **required** `tenant_id: StrictStr = Field(..., min_length=1)`. Routing logic in `elasticsearch.py`/`s3.py`/`adaptors/to_type_agnostic_doc.py` dispatches via `isinstance(document, TypeAgnosticDocumentTenant)` (or `_is_tenant_flat_source`, which additionally handles raw ES `_source` dicts) instead of `scheme.is_tenant` + attribute access.

**Why this matters for future reviews:** the base `TypeAgnosticDocument`/`TypeAgnosticDocumentFlat` no longer have a `tenant_id` attribute at all (`hasattr(base, "tenant_id") is False`) — any new code that does `scheme.is_tenant` and then unconditionally reads `document.tenant_id` will `AttributeError` on a base instance. Always check for `isinstance(document, TypeAgnosticDocumentTenant)` (or the flat equivalent) before touching `tenant_id`, and confirm the check is computed once outside any per-chunk comprehension, not re-evaluated per item.

**Update (DOCS-1059 round 2, verified):** `IngestionSchemeConfig` gained required `class_model: type[TypeAgnosticDocument]` + `class_model_flat: type[TypeAgnosticDocumentFlat]` fields (both `Field(exclude=True)`, resolved via `IngestionSchemeConfig.model_rebuild()` after the doc classes are defined later in the same file, since the field annotations are forward-referenced as strings). All 7 `INGESTION_SCHEME_CONFIG_MAP` entries populate both. Call sites now replace ad-hoc `isinstance(document, TypeAgnosticDocumentTenant)` with `scheme_config.class_model is TypeAgnosticDocumentTenant` (identity, not `isinstance`) followed by a `cast(...)` for the `tenant_id` access, e.g. `elasticsearch.py::index_document_type_agnostic`. This is safe only because `S3GatewayV2.__get_type_agnostic_document` validates every S3-loaded document against `INGESTION_SCHEME_CONFIG_MAP[scheme].class_model`, so a tenant-scheme document is guaranteed by construction (not by a runtime check at the cast site) to actually be a `TypeAgnosticDocumentTenant` instance. `aggregate_type_agnostic_document` similarly dropped its dict/instance-sniffing `_is_tenant_flat_source` helper for a required `class_model_flat: type[TypeAgnosticDocumentFlat]` parameter every caller must now pass explicitly (production via `scheme_config.class_model_flat`; tests via the concrete flat class).

**How to apply going forward:** if a future diff adds a `class_model`/`class_model_flat` identity dispatch or a tenant-type `cast` that bypasses `INGESTION_SCHEME_CONFIG_MAP`-driven construction, flag it — the cast's safety depends entirely on the S3 load path enforcing the class per scheme.

### Speculative parameter symmetry across `S3GatewayV2`'s sibling methods (DOCS-1052)

When a diff threads a new optional param (e.g. `source_bucket`/`source_key`) through *all* of `get_type_agnostic_documents`/`put_/tag_/get_type_agnostic_tags/del_type_agnostic_documents` "for symmetry," check each call site individually — it's common for one sibling (typically `del_type_agnostic_documents`, called from the *typed*-document delete path via `delete_typed_documents`, which operates on `EventIngestionTypedDoc` — a class with no `source_bucket`/`source_key` fields at all) to end up with zero real callers passing non-default values. This is distinct from the accepted "port/adapter default drift" pattern above (that's about signature defaults; this is about the param having no live caller at all). Flag as a should-fix/note-level speculative-generality concern, not a blocker — it's inert, not dangerous, but is dead surface area until a real external-delete use case exists.

### `SingletonBase` (`src/utils/design_patterns.py`) caches the instance but not init — `__init__` reruns on every call

`SingletonBase.__new__` returns the same cached `_instance`, but doesn't override `__init__` — Python calls `__init__` unconditionally after `__new__` regardless of whether the instance is fresh or reused. So any singleton subclass whose `__init__` does real work (e.g. `TelKitGateway.__init__` → `self.instrument()`, which calls `telkit.initialise(...)`, `create_counter(...)` ×5, and — as of DOCS-1084 — `BotocoreInstrumentor().instrument()`) will silently redo that work if the class is ever instantiated a second time. Confirmed (DOCS-1084) this is currently inert: `TelKitGateway()` has exactly one call site in production (`entrypoint.py` `consume_messages()`). Also confirmed the OTel `BotocoreInstrumentor` piece specifically is safe even under a hypothetical re-init: `opentelemetry.instrumentation.instrumentor.BaseInstrumentor` (its parent) is itself a class-level singleton with an `_is_instrumented_by_opentelemetry` guard — a second `.instrument()` call just logs a warning and no-ops, verified directly against the installed `opentelemetry-instrumentation-botocore==0.62b0` source in `.venv`.

**How to apply:** don't flag "no single-init guard" alone as a blocker for any `SingletonBase` subclass — check for a second real call site first (there usually isn't one). Do flag if a diff adds a second call site to a `SingletonBase` subclass whose `__init__` calls anything non-idempotent (SSM fetch, counter registration, non-OTel-BaseInstrumentor instrumentation).

### `opentelemetry.sdk.trace.ReadableSpan.attributes` is `Mapping[...] | None` — direct indexing fails mypy

Tests using the `InMemorySpanExporter` pattern (`exporter.get_finished_spans()[i].attributes["key"]`) will fail mypy (`not indexable` on an `Optional` type) unless preceded by `assert span.attributes is not None` or replaced with `.get(...)`. Confirmed DOCS-1084: `tests/externals/test_telemetry.py` shipped with 3 such errors despite `ruff-check`/`ruff-format` and a runtime pass — mypy is the only gate that catches it, and `tests/CLAUDE.md` explicitly requires new test code to type-check.

**How to apply:** whenever a diff adds an OTel SDK-exporter-based test (`InMemorySpanExporter`, `ConsoleSpanExporter`, etc.) that indexes `span.attributes[...]`, run `mypy` on that specific file rather than trusting a reported pre-commit PASS — this is an easy silent gap because ruff doesn't catch it and pytest runs fine at runtime.

**Confirmed recurring (DOCS-1059, PR #275, R3 rounds):** `tests/externals/test_telemetry.py` added 6+ more `span.attributes["messaging.9fin.*"]` indexing lines on top of the 3 pre-existing DOCS-1084 instances — same silent gap, not fixed. Root cause pinned down: the pre-commit mypy hook (`.pre-commit-config.yaml`, `mirrors-mypy`) only lists `pydantic`/`types-requests`/`types-pyyaml`/`types-cachetools` as `additional_dependencies` — `opentelemetry-*` is never installed into that hook's isolated venv, so `span.attributes` types as `Any` there and the "not indexable" check never fires. A direct `uv run --active mypy <file>` (using the project's real `.venv`, where opentelemetry *is* installed) reproduces the errors immediately. Also confirmed `.github/workflows/on-pr.yml` CI just calls `make pre-commit` + `make test` — no separate stricter mypy invocation — so this gap is not caught in CI either, not just locally. Treat as a should-fix note (not a blocker, since it ships already-accepted elsewhere), but call it out explicitly every time it recurs rather than letting a clean `make pre-commit` imply type-safety of this pattern.

### Terraform variable descriptions don't auto-update when IAM scope broadens

`terraform/document_ingestion_infra/__variables.tf`'s `additional_ingestion_source_bucket_arns` variable description ("External S3 bucket ARNs the ingestion consumer can **read**...") went stale after DOCS-1052 broadened `aws_iam.tf`'s corresponding grant from read-only to read/write/tag/delete/list — the `.tf` file with the actual IAM statement got an updated inline comment, but the separate `variables.tf` docstring wasn't touched. When reviewing an IAM permission-scope change, check both the statement's own comment (usually updated) and the variable's `description` field (often missed, since it's a different file and not adjacent in the diff) — flag stale variable descriptions as a should-fix docs note.
