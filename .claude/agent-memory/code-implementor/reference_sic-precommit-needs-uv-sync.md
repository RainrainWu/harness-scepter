---
name: sic-precommit-needs-uv-sync
description: search-infra-connector — run `make uv-sync` before `make pre-commit` in a fresh worktree or the pyrefly hook fails to spawn
metadata:
  type: reference
  repo: search-infra-connector
---

In `search-infra-connector`, `make pre-commit` runs `uv run --active pre-commit run --all-files`. The `pyrefly` hook is a local hook bound to the active venv, but pre-commit's own fresh `.venv` does not include it. On a brand-new worktree this fails with `Failed to spawn: pyrefly — No such file or directory (os error 2)` while every other hook (ruff, terraform fmt/tflint/trivy) passes.

**Why:** pyrefly is a dev-group dependency installed by `make uv-sync`, not by pre-commit's environment bootstrap.

**How to apply:** In a freshly created worktree, run `make -C <wt> uv-sync` before `make -C <wt> pre-commit`. A pyrefly spawn error alone is an env-ordering issue, not a real validation failure.
