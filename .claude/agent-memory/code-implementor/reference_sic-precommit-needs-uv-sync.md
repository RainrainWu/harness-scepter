---
name: sic-precommit-needs-uv-sync
description: search-infra-connector — run `make uv-sync` before `make pre-commit` in a fresh worktree, or the pyrefly hook fails to spawn.
metadata:
  type: reference
  repo: search-infra-connector
---

`make pre-commit` runs `uv run --active pre-commit run --all-files`. The `pyrefly` hook is a local hook bound to the active venv, and pyrefly is a dev-group dependency installed by `make uv-sync`, not by pre-commit's own environment bootstrap.

So on a brand-new worktree it fails with `Failed to spawn: pyrefly — No such file or directory (os error 2)` while every other hook passes.

**How to apply:** run `make -C <worktree> uv-sync` before `make -C <worktree> pre-commit`. A pyrefly spawn error on its own is env ordering, not a real validation failure.
