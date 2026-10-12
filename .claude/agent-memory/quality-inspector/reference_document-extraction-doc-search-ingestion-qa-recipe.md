---
name: document-extraction-doc-search-ingestion-qa-recipe
description: How to run pre-commit and the tox test suite for pipeline/v2/lambdas/document-search-ingestion without `task` installed, and why the pre-commit DVC-hook chatter about missing .pdf cache entries is not a failure.
metadata:
  type: reference
  repo: document-extraction
---

For `pipeline/v2/lambdas/document-search-ingestion` in `document-extraction`, `taskfile.yml`'s
`test` task is `uvx --with tox-uv tox {{.CLI_ARGS}}`, run with a CodeArtifact env block
(`x-codeartifact-env`). Without `task` installed, reproduce directly:

```
export UV_INDEX="ninefin-prod-repo=https://ninefin-prod-137297669235.d.codeartifact.eu-west-1.amazonaws.com/pypi/ninefin-prod-repo/simple/"
export UV_INDEX_NINEFIN_PROD_REPO_USERNAME="aws"
export UV_INDEX_NINEFIN_PROD_REPO_PASSWORD="$(nine aws codeartifact token)"
uvx --with tox-uv tox
```

`nine aws codeartifact token` is a read-only credential fetch (not a resource
mutation), so running it directly is fine even though rule §1 blocks mutating cloud
commands. tox runs pytest + flake8 + mypy across `src/ tests/ evals/ scripts/`; a
clean run reports `py312: OK`, `flake8: OK`, `mypy: OK`.

Repo-root `pre-commit run --files <paths>` (paths relative to the worktree root)
also runs a `dvc-pre-commit` hook. Its "changed outs: not in cache" lines for
`pipeline/v2/lambdas/orchestration/input/*.pdf` are pre-existing DVC-tracked fixture
state in the worktree, unrelated to any diff — pre-commit's own exit code (echo `$?`
right after, since the tool's own status lines don't include a "Failed" marker for
this hook) is the authority on pass/fail, not the presence of that text block.

Both `git -C <worktree>` (worktree root has no CLAUDE.md; it's gitignored — read the
main checkout's copy) and the shell-safety rule against inline `$(...)` in Bash-tool
calls apply: write the exports + tox invocation into a script under the scratchpad
and invoke that script by literal path, rather than passing `$(nine aws codeartifact
token)` inline to the Bash tool.
