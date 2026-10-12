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

`make test` also wraps pytest in `nine aws exec -a staging` — `config.py` resolves ES credentials from SSM at import time, so plain `uv run pytest` dies with `botocore.exceptions.NoRegionError`, and an expired SSO session shows up as a 60s wait ending in `unable to create SSO Token: … waited 1 minute for authentication` (it opened a browser nobody clicked). Neither is a test failure; re-run `make test` so the login prompt can be completed.

Two corollaries: there is no way to run a `-k` subset (the target's pytest args are fixed and raw `uv run pytest -k …` hits the same NoRegionError at collection) — run `make test` and grep its `-v` output for the test names instead. And every `CLAUDE.md` in this repo is gitignored, so a fresh worktree has none; read the repo-level, `src/` and `terraform/` ones from the primary clone at `~/Repositories/9fin/search-infra-connector/`.
