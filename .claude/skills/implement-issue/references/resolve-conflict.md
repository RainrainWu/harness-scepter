# Conflict-resolution path (existing PR with `mergeStateStatus: "dirty"`)

Entered when the PR has an actual textual conflict with `origin/main`. Main thread has already completed: ticket selection, PR discovery, mergeable-state detection.

The whole path mirrors pr-refinement's step shape (RC1 plan → RC2 worktree → RC3 implement → RC4 verify → RC5 gate → RC6 push) so the same subagents are reused; only RC1 and RC3's briefs and RC6's messaging differ.

## RC1 — Plan the resolution (arch-designer, **background**)

Delegate to `arch-designer` with `run_in_background: true`. Ack one line — e.g. `Kicked off arch-designer to plan the conflict resolution — I'll relay when it lands.` — then end the turn.

### arch-designer brief

Literals: repo, PR number, branch name, head SHA, baseSha (per Linear diff), main clone path. Instruction:

> The PR has a textual conflict with `main`. Fetch, analyse, and return a resolution plan.
>
> 1. **Baseline.** `git fetch --all`; `rev-list --left-right --count origin/main...origin/<branch>` to confirm divergence.
> 2. **What landed on main since baseSha.** `git log --oneline <baseSha>..origin/main`. For every commit, extract the ticket ID from the Conventional Commit prefix (`<type>: DOCS-NNNN <summary>`) and the PR number from the squash-merge `(#NNN)` suffix. For each meaningful commit (ignore renovate/dep-bump churn unless it overlaps the branch), fetch **both** the Linear ticket (`mcp__linear__get_issue` includeRelations, `list_comments`) **and** the merged PR (`mcp__github__pull_request_read` `get` + `get_diff`) so the plan describes not just what changed but *why* it was merged and what the design intent was.
> 3. **Predict conflict surface WITHOUT `git merge-tree`** (it stalled a prior session — use `git diff --name-only <baseSha> origin/main` intersected with `git diff --name-only <baseSha> origin/<branch>` for the candidate set; per-file `git show origin/main:<path>` and `git show origin/<branch>:<path>` to describe the shape difference; time-budget ~90s per file).
> 4. **Strategy** — recommend `merge` (default; matches branches that already carry `Merge branch 'main' into ...` commits) or `rebase` (only when the branch has a clean linear history worth preserving), with a one-line rationale.
> 5. **Semantic conflicts** — changes that git will auto-merge but that break assumptions on the other side (mock shapes, fixture collisions, renamed params, removed constructor fields, type changes). Enumerate per site.
> 6. **Post-merge validation** — grep list for stale patterns + `make pre-commit` + `make test`.
> 7. **Open questions** — anything R3 shouldn't decide unilaterally (typically empty).
>
> Do NOT run `git merge`, `git rebase`, or edit files. Return the plan only.

### Main thread on notification

Parse the plan. Relay a condensed summary — the merged-commit list (with ticket IDs), strategy, one-line-per-conflict-file summary, semantic conflicts count. If there are open questions, gate them via `AskUserQuestion` (one per decision) before proceeding to RC2.

## RC2 — Set up worktree from existing branch

Invoke the bundled script — same as pr-refinement R2:

```bash
bash /Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/implement-issue/scripts/setup-refinement-worktree.sh <repo> <branch-name>
```

Read `WT=<path>` from stdout and use the literal path afterwards.

## RC3 — Merge/rebase + hand-resolve (code-implementor, **background**)

Spawn `code-implementor` with `run_in_background: true`. Ack one line, end turn.

### code-implementor brief

Literals: repo, branch name, worktree path, strategy (from RC1), per-file resolution plan (from RC1). Instruction:

> Execute the strategy per plan. Default:
> ```bash
> git -C <worktree> fetch origin main
> git -C <worktree> merge origin/main --no-commit --no-ff
> ```
> `--no-commit` gives you the chance to fix textual + semantic conflicts before the merge commit lands. `--no-ff` forces a merge commit.
>
> Hand-resolve textual conflicts per RC1's per-file instructions. Address semantic conflicts even where git auto-merged. Do NOT silently drop content from either side — every intended change on both parents must survive.
>
> Run the grep validation checks from RC1's plan (stale-pattern hunt).
>
> Quality gate: `make -C <worktree> pre-commit` then `make -C <worktree> test`. Both must pass. Fresh worktree venv may need `make uv-sync` first. **Stage resolved files (`git add -A`) BEFORE running pre-commit** — mypy will otherwise trip on `Duplicate module` because git lists unmerged paths across multiple stages.
>
> Once green, finalize the merge commit:
> ```bash
> git -C <worktree> -c commit.gpgsign=false commit --no-edit
> ```
> `--no-edit` accepts git's default `Merge branch 'main' into <branch>` message, matching the branch's established merge-commit pattern.
>
> Do NOT push, do NOT edit the PR.
>
> Return: merge commit SHA (short + full), files resolved (category per file — textual / semantic / auto), `pre-commit` + `make test` results, grep-validation output, any unexpected findings.

On the completion notification: relay the merge commit SHA + a one-line summary of the resolution.

## RC4 — Verify (quality-inspector, **background**)

Same shape as pr-refinement R4 — spawn with `run_in_background: true`, ack one line, end turn. Brief the inspector on:
- Worktree path + merge commit SHA.
- What both parents' functional changes should look like post-merge (from RC1).
- Verdict driver: `make -C <worktree> pre-commit` clean → 🟢; non-clean → 🔴.
- Grep checks: `git diff --check` (no leftover conflict markers) + RC1's stale-pattern list.
- Merge commit shape: confirm two parents on `git show --stat HEAD`.

**If verify surfaces concerns, loop back to RC3** with the findings as fix scope (implementer skips worktree setup; stages on top). Re-run RC4. RC5 only fires once RC4 returns 🟢.

## RC5 — Push gate

`AskUserQuestion` (`header: "Push"`) with four options:
- **Push** *(recommended)* — advance the branch on origin; run RC6.
- **Commit, don't push** — merge commit stays local; skip RC6 and Step 5.
- **Refine** — loop back to RC3 with additional guidance.
- **Discard** — `git reset --hard origin/<branch>` in the worktree; drop the merge commit; keep the worktree for further work OR remove per taste.

## RC6 — Push, summary comment, update PR body

1. `git -C <worktree> push origin <branch-name>` — PR auto-updates with the merge commit.
2. **No thread replies, no resolutions.** Merge rounds address no review threads.
3. **Post reconciliation summary comment.** Capture the timestamp once — `bash /Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/implement-issue/scripts/london-timestamp.sh`. Post via `gh:pr-comment` — same compact shape as pr-refinement's R6 summary (blockquote header + one-line body, bare SHA, no per-file resolution detail):
   ```markdown
   > 🤖 This PR was reconciled by Rain's Claude agent at <timestamp>

   Merged `origin/main` in commit <short-sha>.
   ```
4. **Update PR description timestamp** via `gh:pr-edit-body`, reusing the timestamp from step 3. Rewrite only the `🤖` line and verb (`initiated`/`refined` → `reconciled`); preserve Summary + References.
5. **Refresh labels.** Follow `references/pr-labels.md` (no-op unless `<repo>` is `search-infra-connector`; merge rounds rarely add new labels).
6. `git -C <repo> worktree remove <worktree-path>` (keep local branch).
7. Confirm: PR URL, merge commit SHA, summary-comment URL, updated timestamp.

Hand back to SKILL.md § Step 5 with the literals verifier needs: PR number, PR URL, `<repo>`, merge commit SHA, `<timestamp>` from step 3, **empty** resolved-thread list, summary-comment URL. Verify (`references/verify.md`) fires unconditionally after any RC6 push.
