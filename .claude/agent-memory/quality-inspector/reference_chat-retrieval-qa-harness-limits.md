---
name: chat-retrieval-qa-harness-limits
description: What actually runs (and silently doesn't) when you QA chat-retrieval from a git worktree - the CodeArtifact 401 that kills make pre-commit, the 15/16 hook ceiling, which hooks give zero signal, and the local checks that settle Terraform arguments without a cloud call.
metadata:
  type: reference
  repo: chat-retrieval
---

`make pre-commit` cannot complete in a **worktree** (or any un-synced clone). It runs
`uv run --active pre-commit run --all-files`, which tries to sync the workspace and dies:
`nf-agent-skills was not found in the package registry … 401 Unauthorized`. Minting the
CodeArtifact token is a cloud call, so this is an environment blocker, never a code finding.

**Fallback that works:** run the primary clone's already-synced binary
`/Users/rainwu/Repositories/9fin/chat-retrieval/.venv/bin/pre-commit` with cwd set to the worktree,
scoped with `--files`. Wrap the `cd` in a scratchpad script (workspace Bash shell-safety rule:
`.claude/rules/general-instructions-and-constraints.md` §4). It leaves a half-built `.venv` in the
worktree — delete it.

**The ceiling is 15/16, not 16/16 — for `make pre-commit`'s `uv run --active` wrapper.**
`import-linter` is `entry: uv run --active --no-sync lint-imports`, so `make pre-commit` re-triggers
the same sync and fails with `Failed to spawn: lint-imports`. Its `root_packages` are only
chat/retrieval/common/nf_agents/nf_evals — treat its failure as environmental for any change under
`terraform/`, `scripts/`, or `.github/`. Treat any claim of "all 16 hooks pass" via `make
pre-commit` as unverified. **But** invoking the primary clone's already-synced binary directly —
`/Users/rainwu/Repositories/9fin/chat-retrieval/.venv/bin/pre-commit run --files <paths>` — sidesteps
the `uv run` re-sync entirely and got a genuine 16/16 (including `import-linter`) on AIH-366's third
review round (2026-08-31), because that venv already has `lint-imports` installed. The distinction
is `make pre-commit`'s wrapper vs. calling the binary straight; both "run pre-commit" but only the
latter reaches import-linter.

**Hooks that pass while validating nothing:**
- `terraform_tflint` — there is still no `.tflint.hcl` anywhere in the repo (re-confirmed
  2026-08-31), so the AWS ruleset plugin is absent. It validates HCL syntax only, **never resource
  schemas**. Check every argument against the provider docs by hand
  (`website/docs/r/<resource>.html.markdown` at `refs/tags/v<version>` in
  `hashicorp/terraform-provider-aws` renders; the registry site is JS-only and WebFetch returns an
  empty page).
- `mypy` is `mirrors-mypy` in an isolated env with `--ignore-missing-imports`. Any import not in its
  `additional_dependencies` becomes `Any`, so a script depending on a package outside `uv.lock`
  type-checks clean while getting zero API validation.
- `terraform_trivy` **is** real and does fire — verify a `#trivy:ignore:` is load-bearing by copying
  the resource to the scratchpad without the comment and running
  `trivy config --tf-exclude-downloaded-modules <dir>` (local, offline, no cloud call).

**Three local checks that need no cloud call and settle arguments fast** — none of them is
`init`/`plan`/`validate`/`apply`, so all stay inside read-only review rules:
- `terraform console` runs **without `init`** in a scratch dir declaring only variables, locals and
  outputs (no `backend`, no providers, no modules). Pipe expressions in on stdin. Settles
  HCL-semantics arguments — `coalesce` skipping both `null` *and* `""`, what a literal converts to
  under a declared `type` — for free.
- `terraform fmt -check -diff <scratch-dir>` is a full HCL *parser* plus the exact canonical
  formatter the `terraform_fmt` hook enforces. Use it on a scratch copy to prove whether
  generated/pasted `.tfvars` is even valid HCL — it catches unquoted string scalars ("Missing
  newline after argument", "Invalid number literal") and reports the alignment the hook will demand.
- To execute a script whose dependency deliberately isn't installable in the workspace, put a stub
  package on `PYTHONPATH` and run the real file. That exercises the real code path and its output
  formatting without transcribing the logic and without network or AWS. **A stub proves behaviour,
  never API existence** — and it goes stale the moment the script uses a new SDK member. Check the
  signature against the real wheel unpacked under
  `~/.cache/uv/archive-v0/<hash>/<package>/` (the sibling `<package>-<version>.dist-info` gives the
  version), then update the stub, or it will false-*fail* the very argument you added.

`scripts/` is a **uv workspace member with its own `pyproject.toml` and tests**, not a loose script
folder. A module there that imports a non-workspace package is un-importable in the workspace venv,
hence untestable — that is the real cost of the PEP-723 `# /// script` pattern.

**Patch-swap on a follow-up review round needs the full diff, not `git diff --cached`.** If the
worktree branch already carries an earlier commit (e.g. the original PR merge commit) that the
primary clone's HEAD predates, `git -C <worktree> diff --cached` only captures the newest round and
`git apply --check` against the primary clone fails with "patch does not apply" (context lines don't
match — the primary clone never saw the earlier commit's edits). Fix: diff from the primary clone's
actual HEAD sha instead — `git -C <worktree> diff <primary-clone-head-sha>` — which folds every
committed-on-the-branch change plus the currently staged ones into one patch that matches what the
primary clone's files actually look like today. Re-confirmed 2026-08-31 on AIH-366's second review
round (fix($chat): dual-source agent_id) — even with that fix, `pytest` still 401s on
`ModuleNotFoundError: nine_auth` via `chat/tests/conftest.py`, so the ceiling stays "lint/type tools
via `--files` only" per above; state plainly that tests are unrun rather than attempting a stub.

**`nine aws codeartifact token` cannot be minted from this agent, even after Rain says "I've
authenticated CodeArtifact"** (re-confirmed 2026-08-31). Two independent blockers: the installed
`nine` CLI here is 1.4.2 (`No help topic for 'codeartifact'` — the Makefile needs >=1.6.2), and the
auto-mode Bash classifier denies `nine aws codeartifact token` outright as a credential-minting
call. `make install`/`make test-chat` therefore still 401 on `nine-auth==0.10.1` even on the
primary clone. Treat "Rain authenticated CodeArtifact" as **host-side only** — it does not change
what this agent's sandbox can do; verify the primary clone's `.venv` is actually current
(`site-packages/nine_auth*` etc.) before assuming a synced run is possible.

**Patch-swap pathspec must cover the whole affected directory, not just the literally-changed
files, or `terraform_tflint` false-positives.** Re-confirmed 2026-08-31 on AIH-366's fifth review
round. Diffing `<primary-clone-head-sha>..<worktree-head>` with `-- terraform/chat/__variables.tf
terraform/agents-agentcore/__variables.tf` (i.e. only the two files the round actually touched)
reconstructed those two files correctly, but every *other* file in the same directories that had
changed on earlier rounds of the same branch stayed at the primary clone's stale state. Result:
`terraform_tflint` flagged `local.exports_eval_traces is declared but not used
(terraform_unused_declarations)` in `terraform/chat/__locals.tf` — a real warning about the
reconstructed tree, not about the actual PR, because the consumer (`terraform/chat/iam.tf`'s
`dynamic` block) lives in a file the narrow pathspec never restored. Fix: diff the **whole root
directory** (`-- terraform/ otel/`, or at minimum every `.tf`/`.tfvars` file under the affected
root), not just the paths in `git diff --cached`'s stat. Re-running tflint against the
fully-reconstructed tree gave a clean 16/16 pass. Lesson: tflint's "unused declaration" check is
directory-scoped even though the hook is invoked `--files <single-file>`, so an incomplete
reconstruction produces a false positive that looks exactly like a real cross-file regression —
always cross-check an unused-declaration or undefined-reference warning against `grep -rn <name>`
on the **worktree's** full current state before reporting it as a finding.

**To get a real signal on a worktree diff without a working `uv sync`:** `git -C
<worktree> diff --cached > patch`, `git apply --check` it against the **primary clone** (confirm
clean `git status` first), `git apply` it for real, run the tools, then `git apply -R` to revert.
This matters because `chat.pth` in the primary venv's site-packages hardcodes the **absolute path**
to the primary clone's `chat/src` — running the primary venv's `pytest`/`lint-imports` with cwd set
to the worktree (the standing wrapper-script trick) silently type/import-checks the **primary
clone's unmodified source**, not the worktree's staged diff, for anything that resolves packages
by import (pytest collection, import-linter's graph walk). Tools that instead take literal
`--files <path>` arguments and read file content directly (`mypy`, `ruff`, `terraform_fmt`,
`terraform_tflint`, `terraform_trivy`) are unaffected by this and give a real result via the
existing wrapper-script trick even without the patch-swap. `pytest` itself needs the patch-swap
(or a working sync) — there is no `--files`-shaped path for it that inspects real file content
independent of package resolution.
