---
name: chat-retrieval-qa-harness-limits
description: What chat-retrieval's QA harness really proves — which pre-commit hooks pass while validating nothing, the worktree patch-swap recipe and its two failure modes, and the local Terraform checks that settle HCL arguments without init/plan.
metadata:
  type: reference
  repo: chat-retrieval
---

# Running QA on chat-retrieval, and what a green run does not prove

**Never quote a hook total.** The count drifts (16 → 17 during Sept 2026). Read the trailing
`Failed` lines, not the tally, and say "every hook green" rather than "N/N".

**`make pre-commit` vs. calling the binary.** `make pre-commit` is `uv run --active pre-commit
run --all-files`; in a worktree with no synced `.venv` it tries to sync, hits CodeArtifact and
401s — an environment blocker, never a code finding. `import-linter` is the hook that exposes
this even when the rest runs, because its `entry` re-enters `uv run`. `ls <worktree>/.venv/bin/
pre-commit` **first**: if the implementer ran `make install`, the plain make target runs the
whole suite honestly. Otherwise invoke the primary clone's already-synced binary
(`/Users/rainwu/Repositories/9fin/chat-retrieval/.venv/bin/pre-commit run --files <paths>`),
which sidesteps the re-sync and does reach `import-linter`. Wrap any required `cd` in a
scratchpad script (§4 of `.claude/rules/general-instructions-and-constraints.md`).

**Hooks that pass while validating nothing:**
- `terraform_tflint` — no `.tflint.hcl` exists in the repo, so no AWS ruleset and **no resource
  schema checking**. It is not inert though: the bundled terraform core rules run, and
  `terraform_unused_declarations` really does fail the hook. That rule is **directory-scoped**
  despite `--files <one-file>`, which is what makes an incomplete patch-swap false-positive.
- `mypy` is `mirrors-mypy` in an isolated env with `--ignore-missing-imports`; any import outside
  its `additional_dependencies` becomes `Any`, so a script depending on a package not in
  `uv.lock` type-checks clean with zero API validation.
- `terraform_trivy` **does** fire, but has a total blind spot on SG ingress scope (measured
  2026-09-09, trivy 0.74.0): `cidr_ipv4 = "0.0.0.0/0"` on an
  `aws_vpc_security_group_ingress_rule` yields **zero** findings. A green trivy says nothing
  about who can reach a port. Validate any "trivy stayed quiet because X" claim with a
  deliberately-open control in the scratchpad, and confirm the harness is live at all by
  checking `AWS-0017` fires on a bare `aws_cloudwatch_log_group`.

**Patch-swap — the way to get real signal on a worktree diff without a working sync.** Diff the
worktree against the **primary clone's actual HEAD sha** (`git -C <worktree> diff
<primary-head-sha>`), not `git diff --cached`: if the branch already carries commits the primary
clone never saw, a `--cached` patch fails `git apply --check` on context lines. Apply, run tools,
`git apply -R`. Two rules:
- **Pathspec must cover the whole affected directory** (`-- terraform/ otel/`), not just the
  literally-changed files — otherwise tflint flags a real-looking "declared but not used" about
  the *reconstructed* tree. Cross-check any unused-declaration warning against `grep -rn <name>`
  on the worktree's true state before reporting it.
- The patch-swap is required for `pytest` and `import-linter` specifically: `chat.pth` in the
  primary venv hardcodes an **absolute** path to the primary clone's `chat/src`, so running those
  with cwd set to the worktree silently checks the *primary clone's* unmodified source. Tools
  taking literal `--files` paths (`mypy`, `ruff`, `terraform_*`) read file content directly and
  are unaffected.

**Three local checks that need no cloud call and stay inside read-only review rules** — none is
`init`/`plan`/`validate`/`apply`:
- `terraform console` runs **without `init`** in a scratch dir declaring only variables, locals
  and outputs (no backend, no providers, no modules). Pipe expressions on stdin. Settles
  HCL-semantics arguments (`coalesce` skipping `null` *and* `""`, literal-to-declared-type
  conversion) for free.
- `terraform fmt -check -diff <scratch-dir>` is a full HCL parser plus the exact canonical
  formatter the hook enforces — the cheapest proof that generated/pasted `.tfvars` is valid HCL.
- To exercise a script whose dependency isn't installable here, put a stub package on
  `PYTHONPATH` and run the real file. **A stub proves behaviour, never API existence** — check
  signatures against the real wheel unpacked under `~/.cache/uv/archive-v0/<hash>/<package>/`
  (the sibling `.dist-info` gives the version) or the stub will false-*fail* your own argument.

`scripts/` is a uv **workspace member** with its own `pyproject.toml` and tests, so a module
there importing a non-workspace package is un-importable in the workspace venv and therefore
untestable — the real cost of the PEP-723 `# /// script` pattern.

For provider *resource arguments*, read `website/docs/r/<resource>.html.markdown` at
`refs/tags/v<version>` in `hashicorp/terraform-provider-aws`; the registry site is JS-only and
WebFetch returns an empty page.
