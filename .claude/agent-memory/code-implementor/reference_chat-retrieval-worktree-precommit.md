---
name: chat-retrieval-worktree-precommit
description: In a fresh chat-retrieval worktree `make pre-commit` fails on CodeArtifact auth; run pre-commit from the primary clone's .venv instead
metadata:
  type: reference
  repo: chat-retrieval
---

`make -C <worktree> pre-commit` runs `uv run --active pre-commit run --all-files`. In a
fresh worktree there is no `.venv`, so uv tries to sync the workspace and dies on
`nf-agent-skills` / `question-categorisation` (CodeArtifact 401) — an agent with no
cloud-write permission cannot mint the token.

Workaround that keeps the same hook set: run the primary clone's already-synced
pre-commit binary with cwd set to the worktree, via a scratchpad script (Bash calls
must not `cd … &&`):

```
cd <worktree>
export VIRTUAL_ENV=/Users/rainwu/Repositories/9fin/chat-retrieval/.venv
"$VIRTUAL_ENV/bin/pre-commit" run --files <changed paths>
```

Stage the files first — pre-commit's `--files` is happier with tracked paths. Delete the
half-built `.venv` the failed `make` leaves in the worktree.

The `import-linter` hook then fails on its own (`Failed to spawn: lint-imports`) because it
declares `language: system` and re-triggers a uv sync in the worktree — environmental, not a
code finding, and it recreates `.venv`, so clean up again after the run. Terraform-only
changes are unaffected: `terraform_fmt` / `terraform_tflint` / `terraform_trivy` all run fine.

Related: [[sic-precommit-needs-uv-sync]], [[gh-active-account-lacks-9fin-access]].
