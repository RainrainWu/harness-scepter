# PR refinement path (existing PR)

Entered when an open PR already exists for the ticket. The main thread has already completed: ticket selection, PR discovery (PR number, URL, repo, branch name), and ticket + Sentry context read. `gh` invocations are defined in [`gh-cli-usages.md`](gh-cli-usages.md). Subagents spawn with `run_in_background: true`, ack in one line, then end the turn — do NOT poll; the task-notification resumes the flow.

## R1 — Fetch + analyse review feedback (arch-designer, **background**)

**`arch-designer`** reads *every* review thread (resolved + unresolved) for full context, cross-references the actual code in the worktree, and returns a structured plan the main thread + code-implementor consume directly. Literals for its brief: repo, PR number, branch name, worktree path (main clone at `/Users/rainwu/Repositories/9fin/<repo>` unless a different worktree exists), ticket context. Instruction:

> - Fetch every review thread on PR #<number> in `9fin/<repo>` via [`gh:review-threads`](gh-cli-usages.md#gh-review-threads) — resolved AND unresolved (resolved threads carry context on what has already been addressed and shouldn't be re-litigated). Also fetch PR-level review bodies via [`gh:pr-level-reviews`](gh-cli-usages.md#gh-pr-level-reviews) — top-level reviews have no thread state; treat any reviewer body not acknowledged in a prior round as outstanding.
> - **Also fetch pending reviews** via [`gh:pending-reviews`](gh-cli-usages.md#gh-pending-reviews). A pending review is an unsubmitted draft whose comments may still change, so refining against one risks reworking against feedback still being drafted — report it *before* any implementation work runs.
> - Source of truth is **thread resolution state**, not timestamps. Timestamp cursors silently drop earlier comments when reviewer and PR-body timestamps use different TZ formats (`Z` vs `+01:00`).
> - For every unresolved thread, cross-reference `<worktree>/<path>:<line>` — read the surrounding code, grep for related identifiers, notice cross-cutting themes (e.g. "5 threads all rename the same enum").
>
> Produce a plan with:
> 1. **Pending reviews** — every review with `state: "PENDING"` (reviewer login, review id, created timestamp, draft comment count). Empty is common; when non-empty put this section FIRST so the main thread can gate on it. Do NOT read the draft bodies — they are unsubmitted.
> 2. **Overall picture** — 2–4 sentences on the reviewer's converging intent this round.
> 3. **Per-thread tasks** — one per unresolved thread: `id` (for `resolveReviewThread` in R6), first-comment `databaseId` (for `/replies` in R6), path/line, comment body, concrete fix. Where threads overlap, note it — do not silently merge.
> 4. **Consistency checks** — what the code-implementor must confirm after edits (e.g. "walk both call paths of `X` after removing the enum").
> 5. **Open questions** — ambiguities that meaningfully affect scope. Empty is expected most rounds.
>
> Do **not** edit files. Read-only.

### Main thread on notification
**Pending-review gate (runs first).** If the plan's `Pending reviews` list is non-empty, interrupt and warn Rain — do NOT set up a worktree or spawn the implementer. Render one line per pending review (`<reviewer-login> · <N> draft comments · created <timestamp>`), then gate via `AskUserQuestion` (`header: "Pending review"`):

- **Stop and wait** *(recommended)* — end the turn immediately so the reviewer can submit; Rain re-runs `/implement-issue` once it lands. Verify does not fire (no PR write).
- **Continue anyway** — log the choice and proceed on submitted feedback only; the pending draft needs a follow-up refinement round once submitted.

Relay the overall picture + task list for visibility. If the arch-designer returned open questions (rare), gate them via `AskUserQuestion` (one question per decision — same pattern as pr-initiation Phase 1b) before proceeding. If it reports every thread resolved and no PR-level reviews outstanding, tell the user and offer to run pr-initiation or stop. Otherwise proceed to R2 with the plan as the fix scope for R3.

## R2 — Set up worktree from existing branch

Invoke the bundled script — fetches origin and adds a worktree tracking `origin/<branch-name>`. Substitute literals before running (no `$VAR` / `$(...)`); read `WT=<path>` from stdout and use that literal path afterwards.
```bash
bash /Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/implement-issue/scripts/setup-refinement-worktree.sh <repo> <branch-name>
```

## R3 — Implement fixes (code-implementor, **background**)

Prompt: repo, branch name, worktree path (already created — instruct it to **skip Step 1** of the implementer brief), the arch-designer plan from R1 as fix scope (overall picture + per-thread tasks + consistency checks — do not cherry-pick), full ticket context. Runs Makefile checks, stages — same return contract as the implementer brief. On the completion notification: parse the contract, show `git -C <worktree> diff --staged`, proceed to R4.

## R4 — Verify (quality-inspector, **background**)

Same as pr-initiation Phase 3 in [`pr-initiation.md`](pr-initiation.md) — review staged changes for correctness, security, test coverage; append the quality report. **The verdict driver is `make -C <worktree> pre-commit`** (non-clean → 🔴; piecemeal tools such as bare `ruff format --check`, `make lint` or `make test` alone are informational only and can pass while `pre-commit` fails on a hook they don't cover). **If verify surfaces concerns, loop back to R3** with findings as fix scope (implementor skips worktree setup; stages on top) and re-run R4. R5 is only reached once verify returns **✅ Ready to ship**.

## R5 — Gate

`AskUserQuestion` (`header: "Push"`): **Push** (PR auto-updates) · **Commit, don't push** · **Refine** (re-run R3) · **Discard** (drop worktree + local branch).

## R6 — Commit, push, reply, resolve, update PR

1. `git -C <worktree> -c commit.gpgsign=false commit -m "fix: <TICKET-ID> address review feedback"`
2. `git push origin <branch-name>` — PR auto-updates with new commit.
3. **Reply + resolve every addressed thread.** For each unresolved thread the implementer addressed this round, do BOTH: [`gh:reply-to-thread`](gh-cli-usages.md#gh-reply-to-thread) using the first-comment `databaseId`, then [`gh:resolve-thread`](gh-cli-usages.md#gh-resolve-thread) with the thread id. **Partial address:** if only part of a thread's feedback was applied (nested reply asked for two things, only one done), post the reply but do NOT resolve — leave the thread open for next round and note the remaining item in the confirmation.
4. **Post refinement summary comment.** Capture the timestamp once — `bash /Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/implement-issue/scripts/london-timestamp.sh` — and reuse it in this step and step 5. Post via [`gh:pr-comment`](gh-cli-usages.md#gh-pr-comment). **Strictly one line — no blank line, no second paragraph, no per-thread detail:**
   ```markdown
   > 🤖 Refined by Rain's Claude agent at <timestamp> — addressed **<N> comments** in <short-sha>.
   ```
   This comment is an anchor, not a report — what changed, why, and what was rejected belong in step 3's per-thread replies, next to the code the reviewer can resolve in place. `<N>` = fully-resolved threads + partially-addressed threads + PR-level reviews acknowledged; count threads/reviews as the unit, not individual comments. Always fires — even when no PR-level reviews existed — so the reviewer gets one canonical summary per round.
5. **Update PR description timestamp** via [`gh:pr-edit-body`](gh-cli-usages.md#gh-pr-edit-body), reusing step 4's timestamp. Rewrite only the `🤖` line and verb (`initiated` → `refined`); preserve Summary + References. **Do not add a section** recording what this round changed — that is what the summary comment and the thread replies are for. Delete any section or loose prose that has crept in beyond those two while you are in there (pr-initiation.md § Commit step 5).
6. **Refresh labels.** Follow `references/pr-labels.md` (no-op unless `<repo>` is `search-infra-connector`; refinement uses "current PR labels" so only new labels get added).
7. `git -C <repo> worktree remove <worktree-path>` (keep local branch).
8. Confirm: PR URL, new commit SHA, threads resolved (list them), threads left partially open, PR-level reviews acknowledged, summary comment URL, updated timestamp, newly applied labels (if any).

Return to SKILL.md § Step 5 — verify runs automatically in this same turn. Hand back: PR number, PR URL, `<repo>`, new commit SHA, `<timestamp>` from step 4, list of thread IDs FULLY resolved this round (partials excluded), summary-comment URL ([verify.md § Boolean benchmarks](verify.md#boolean-benchmarks)).
