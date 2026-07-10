---
name: search-infra-connector-precommit-allfiles
description: search-infra-connector's `make pre-commit` runs ruff/mypy over --all-files locally, so it can surface and auto-fix unrelated pre-existing lint drift outside the diff under review
metadata:
  type: reference
  repo: search-infra-connector
---

`make pre-commit` in `search-infra-connector` sets `PRECOMMIT_FILES=--all-files` when `CI` is unset (i.e. when run locally), vs. `--files <changed files>` in CI. Running it locally on a worktree can therefore auto-fix (via `ruff-check`/`ruff-format` hooks) formatting issues in files that are NOT part of the change being reviewed — these show up as unstaged modifications after the run.

**Why:** the repo's Makefile branches on `ifdef CI` to decide the file scope for pre-commit; this is intentional for CI (fast, scoped) but means local runs are whole-repo.

**How to apply:** when running `make pre-commit` in this repo during a review, always check `git status`/`git diff` afterward for unstaged changes to files outside the reviewed diff. Revert those (`git checkout -- <file>`) before reporting pass/fail, and instead scope the check to just the changed files directly, e.g. `uv run --active pre-commit run --files <path1> <path2>`, to get a clean isolated signal.
