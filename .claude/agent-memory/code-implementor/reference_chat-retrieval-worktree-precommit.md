---
name: chat-retrieval-worktree-precommit
description: Run `make install` in a chat-retrieval worktree before `make pre-commit` — import-linter fails on a borrowed or half-built venv, and a CodeArtifact 401 is the one case that forces the fallback
metadata:
  type: reference
  repo: chat-retrieval
---

`make -C <worktree> pre-commit` runs `uv run --active pre-commit run --all-files`, so run
`make -C <worktree> install` first. Without a worktree-local `.venv`, `import-linter` is the
hook that breaks: `Failed to spawn: lint-imports` when borrowing the primary clone's venv via
`VIRTUAL_ENV`, and `Package 'chat' is a namespace package (see PEP 420)` when the worktree's own
`.venv` is half-built — in that state `import chat` silently resolves to the **primary clone's**
`chat/`. Check `site-packages` holds more than `common.pth` before believing a venv; read the
namespace-package error as "venv incomplete", never as a repo problem.

**Never assert a hook count.** The set grows (16 on 2026-09-07, 17 on 2026-09-22). Read the
trailing `Failed` lines and require every hook green; a total proves nothing.

The only failure that forces the fallback is a CodeArtifact 401 on `nf-agent-skills` /
`question-categorisation` — an agent cannot mint that token. Then run the primary clone's
pre-commit binary with cwd set to the worktree (one hook short, `import-linter`), via a
scratchpad script exporting
`VIRTUAL_ENV=/Users/rainwu/Repositories/9fin/chat-retrieval/.venv`, with the files staged.
Delete the half-built `.venv` the failed `make` leaves behind. Terraform-only changes are
unaffected either way.

Related: [[bash-tool-environment-traps]], [[sic-precommit-needs-uv-sync]].
