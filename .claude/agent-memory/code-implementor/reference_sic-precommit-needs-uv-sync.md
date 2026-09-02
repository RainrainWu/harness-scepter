---
name: sic-precommit-needs-uv-sync
description: search-infra-connector — run `make uv-sync` first in a fresh worktree, or `make pre-commit` (pyrefly) and `make test` (pytest) fail to spawn.
metadata:
  type: reference
  repo: search-infra-connector
---

`make pre-commit` runs `uv run --active pre-commit run --all-files`. The `pyrefly` hook is a local hook bound to the active venv, and pyrefly is a dev-group dependency installed by `make uv-sync`, not by pre-commit's own environment bootstrap.

So on a brand-new worktree it fails with `Failed to spawn: pyrefly — No such file or directory (os error 2)` while every other hook passes.

Worse: a scoped `make pre-commit PRECOMMIT_FILES="--files …"` on a terraform-only change *creates* a bare `.venv` (62 packages, no dev group) and passes, so the next `make test` dies with `Failed to spawn: pytest`.

**How to apply:** run `make -C <worktree> uv-sync` first, before either `make pre-commit` or `make test`. A pyrefly/pytest spawn error on its own is env ordering, not a real validation failure.
