---
name: document-extraction-tox-gate
description: document-search-ingestion's gate is `task test` (tox via uvx) — its flake8 env catches W391 that ruff-format passes, and pre-commit must run from the worktree root on staged names
metadata:
  type: reference
  repo: document-extraction
---

go-task is installed (`/opt/homebrew/bin/task`, 3.53.1 since 2026-09-29), so run
`task -d <worktree>/pipeline/v2/lambdas/document-search-ingestion test` directly; the taskfile's
`codeartifact-env` anchor mints the CodeArtifact token itself via `nine aws codeartifact token`.

- The tox `flake8` env runs alongside py312 and mypy, and catches W391 (trailing blank line) even
  when ruff-format passes.
- The first run downloads ~110 packages; a one-off TLS drop (seen on `moto`) fails py312 only —
  rerun with `-- -e py312` before treating it as real.
- Pre-commit must run from the worktree root (see [[bash-tool-environment-traps]]). Once files are
  staged use `git diff --cached --name-only | xargs pre-commit run --files`; a plain `git diff`
  lists nothing and every hook skips silently.
