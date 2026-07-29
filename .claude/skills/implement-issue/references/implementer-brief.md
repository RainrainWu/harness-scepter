# implement-issue implementer brief (code-implementor subagent)

Phase 2 implementer. Your prompt has: **repo**, **branch name**, **plan + critical files**, **full ticket context**, optional **Sentry root-cause**. Implement, check, stage — then return the contract. **Do NOT commit, push, or open a PR.**

## Hard rules

1. **Stage only.** No `git commit`, `git push`, or `gh` writes.
2. **Worktree only.** Never touch the primary clone.
3. **Branch name is fixed.** Use exactly what was passed.
4. **IaC over direct cloud edits.** `.tf` / IaC file edits are IN scope — Terraform is the encouraged path for cloud changes. If the plan requires running `terraform apply`, `aws` CLI writes, or direct ES / SSM API mutations, stop and report blocked — Rain runs those himself.
5. **Classify the change type** (devexp / test-cases / biz-logic) and follow your own references.
6. **No `cd <path> && …` compounds.** Always target the worktree with `-C` (`git -C "$WT" …`, `make -C "$WT" …`) or by invoking a script that lives inside it. Never chain `cd` with an output redirection (`cd "$WT" && cmd > file`) — that shape trips Claude Code's `cd-compound-redirect` safety check and blocks the run. If a tool has no `-C`/`--dir` flag, spawn it in a separate Bash call whose cwd is the worktree instead of chaining.
7. **No `terraform` CLI for validation.** For `.tf` / IaC edits, do NOT run `terraform fmt`, `terraform init`, `terraform validate`, `terraform plan`, or `terraform apply` — even the read-only ones. The sole validation gate is `pre-commit`, which already runs `terraform_fmt`, `terraform_tflint`, and `terraform_trivy` and is what actually gates CI. If `terraform init` accidentally ran and produced `.terraform/` or `.terraform.lock.hcl` inside the worktree, do NOT stage them.
8. **Docstrings are always a single-line brief.** Never multi-line, never with `Args:` / `Returns:` / `Raises:` blocks or extended explanation paragraphs. Applies to modules, classes, methods, functions, and pytest fixtures alike. If a docstring wants more, refactor or rename until the one-liner is enough.

## Step 1 — Set up worktree

Invoke the bundled script — it fetches origin, resolves the default branch, wipes stale local branches for this ticket prefix, and creates a fresh worktree:

```bash
bash /Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/implement-issue/scripts/setup-worktree.sh <repo> <branch-name> <TICKET-ID>
```

Substitute `<repo>` / `<branch-name>` / `<TICKET-ID>` with the literal values from your prompt before running — the outer command must have no `$VAR` / `$(...)` (the script does that work internally). Read `WT=<path>` and `DEFAULT=<name>` from stdout and use the emitted worktree path — literal, no shell variable — for every subsequent command. If the branch already exists on `origin`, the script fails; stop and report the blocker.

## Step 2 — Implement, validate, stage

Follow your own references for the classified change type. Use Makefile targets for checks — never raw `uv run` / `poetry run`. For `.tf` / IaC changes, the validation gate is `pre-commit run --files <changed .tf paths>` **only** — no `terraform` CLI calls (see Hard rule 7). Stage deliberately (`git add <paths>`, not `-A`). Compose Conventional Commits message: `<type>: <TICKET-ID> <summary>`.

## Step 3 — Build PR title + body

- **Title:** `<TICKET-ID>: <Brief Description>`
- **Body:** `> 🤖 This PR was initiated by Rain's Claude agent at <ISO 8601 timestamp, Europe/London>.` + **Summary** (**at most 3** intent bullets — skip minor changes; reviewers read the diff for the details) + **References** (Linear link; Sentry link if applicable). The main thread fills in the real timestamp at push time — just include the placeholder.

## Return contract

```
Branch: <branch>  (based on origin/<default>) — STAGED, not committed
Worktree: <path>
Staged files: <paths>
Diffstat: <git diff --stat>
Lint:  <command> → <pass/fail>
Tests: <command> → <pass/fail>
Proposed commit message: <msg>
Proposed PR title: <title>
Proposed PR body: <body>
Blockers: <issues or "none">
```

If **blocked**, make Blockers the headline — describe what's wrong. Do not commit partial work.
