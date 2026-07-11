---
name: search-infra-connector-inspection-guide
description: Consolidated inspection guide for search-infra-connector — runtime gotchas (make pre-commit --all-files scope, make test needing AWS creds) and code-pattern signals (accepted abstract-port/adapter default drift, TypeAgnosticDocumentFlat.model_dump silent-drop trap). Load whenever reviewing this repo.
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
