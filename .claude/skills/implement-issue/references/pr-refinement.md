# PR refinement path (existing PR)

Entered when an open PR already exists for the ticket. The main thread has already completed: ticket selection, PR discovery (PR number, URL, repo, branch name), and ticket + Sentry context read.

All `gh` invocations referenced below are defined in [`gh-cli-usages.md`](gh-cli-usages.md) — click the anchor for the exact command shape.

## R1 — Fetch + analyse review feedback (arch-designer, **background**)

Delegate to **`arch-designer`** with `run_in_background: true` — the main session must not block on GraphQL calls or comment triage. It reads *every* review thread (resolved + unresolved) for full context, cross-references with the actual code in the worktree, and returns a structured plan the main thread + code-implementor can consume directly.

**Acknowledge and end turn.** Emit one line — e.g. `Kicked off arch-designer to fetch + analyse review threads — I'll relay the plan when it lands.` — then end the turn. Do NOT poll; the task-notification resumes this flow.

### arch-designer brief

Literals for the subagent: repo, PR number, branch name, worktree path (main clone at `/Users/rainwu/Repositories/9fin/<repo>` unless a different worktree exists), ticket context. Instruction:

> Fetch every review thread on PR #<number> in `9fin/<repo>` via [`gh:review-threads`](gh-cli-usages.md#gh-review-threads) — resolved AND unresolved (resolved threads carry context on what has already been addressed and shouldn't be re-litigated). Also fetch PR-level review bodies via [`gh:pr-level-reviews`](gh-cli-usages.md#gh-pr-level-reviews) — top-level reviews have no thread state; treat any reviewer body not acknowledged in a prior round as outstanding.
>
> **Also fetch pending reviews** via [`gh:pending-reviews`](gh-cli-usages.md#gh-pending-reviews). A pending review is a draft the reviewer has not yet submitted — its comments are not final and may change before the reviewer clicks "Submit review". Refining against one risks reworking against feedback that's still being drafted, so this must be reported *before* any implementation work runs.
>
> Source of truth is **thread resolution state**, not timestamps. Timestamp cursors silently drop earlier comments when reviewer and PR-body timestamps use different TZ formats (`Z` vs `+01:00`).
>
> For every unresolved thread, cross-reference `<worktree>/<path>:<line>` — read the surrounding code, grep for related identifiers, notice cross-cutting themes (e.g. "5 threads all rename the same enum").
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

Parse the plan.

**Pending-review gate (runs first).** If the plan's `Pending reviews` list is non-empty, interrupt and warn Rain — do NOT set up a worktree or spawn the implementer. Render one line per pending review (`<reviewer-login> · <N> draft comments · created <timestamp>`), then gate via `AskUserQuestion` (`header: "Pending review"`):

- **Stop and wait** *(recommended)* — end the turn so the reviewer can submit; Rain can re-run `/implement-issue` once it lands.
- **Continue anyway** — proceed with only the submitted feedback; the pending draft will need a follow-up refinement round after it's submitted.

On **Stop and wait** end the turn immediately (verify does not fire — no PR write). On **Continue anyway** log the choice and proceed.

Relay the overall picture + task list for visibility. If the arch-designer returned open questions (rare), gate them via `AskUserQuestion` (one question per decision — same pattern as pr-initiation Phase 1b) before proceeding. If it reports every thread resolved and no PR-level reviews outstanding, tell the user and offer to run pr-initiation or stop. Otherwise proceed to R2 with the plan as the fix scope for R3.

## R2 — Set up worktree from existing branch

Invoke the bundled script — fetches origin and adds a worktree tracking `origin/<branch-name>`:
```bash
bash /Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/implement-issue/scripts/setup-refinement-worktree.sh <repo> <branch-name>
```
Substitute literals before running (no `$VAR` / `$(...)`). Read `WT=<path>` from stdout and use that literal path afterwards.

## R3 — Implement fixes (code-implementor, **background**)

Spawn **`code-implementor`** with `run_in_background: true`. Prompt: repo, branch name, worktree path (already created — instruct it to **skip Step 1** of the implementer brief), the arch-designer plan from R1 as fix scope (overall picture + per-thread tasks + consistency checks — do not cherry-pick), full ticket context. Runs Makefile checks, stages — same return contract as the implementer brief.

**Acknowledge and end turn.** Emit one line — e.g. `Kicked off implementer in the background — I'll relay the diff + staged files when it lands.` — then end the turn.

On the completion notification: parse the return contract, show `git -C <worktree> diff --staged`, proceed to R4.

## R4 — Verify (quality-inspector, **background**)

Same as pr-initiation Phase 3 — spawn with `run_in_background: true`, ack one line, end the turn. On the completion notification: review staged changes for correctness, security, test coverage; append quality report. **The verdict driver is `make -C <worktree> pre-commit`** — the prompt MUST require the inspector to run it and treat a non-clean result as 🔴. Piecemeal tools (bare `ruff format --check`, `make lint`, `make test` alone) are informational only; they can pass while `pre-commit` still fails on a hook the naked tool didn't cover. **If verify surfaces concerns, loop back to R3** with findings as fix scope (implementor skips worktree setup; stages on top). Re-run R4. R5 is only reached once verify returns **✅ Ready to ship**.

## R5 — Gate

`AskUserQuestion` (`header: "Push"`): **Push** (PR auto-updates) · **Commit, don't push** · **Refine** (re-run R3) · **Discard** (drop worktree + local branch).

## R6 — Commit, push, reply, resolve, update PR

1. `git -C <worktree> -c commit.gpgsign=false commit -m "fix: <TICKET-ID> address review feedback"`
2. `git push origin <branch-name>` — PR auto-updates with new commit.
3. **Reply + resolve every addressed thread.** For each unresolved thread the implementer addressed this round, do BOTH: [`gh:reply-to-thread`](gh-cli-usages.md#gh-reply-to-thread) using the first-comment `databaseId`, then [`gh:resolve-thread`](gh-cli-usages.md#gh-resolve-thread) with the thread id. **Partial address:** if only part of a thread's feedback was applied (nested reply asked for two things, only one done), post the reply but do NOT resolve — leave the thread open for next round and note the remaining item in the confirmation.
4. **Post refinement summary comment.** Capture the timestamp once — `bash /Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/implement-issue/scripts/london-timestamp.sh` — and reuse it in this step and step 5. Post via [`gh:pr-comment`](gh-cli-usages.md#gh-pr-comment) with body:
   ```markdown
   > 🤖 This PR was refined by Rain's Claude agent at <timestamp>

   Addressed **<N> comments** in commit <short-sha>.
   ```
   `<N>` = (fully-resolved threads) + (partially-addressed threads) + (PR-level reviews acknowledged). Count threads/reviews as the unit, not individual comments. Always fires — even when only threads were addressed and no PR-level reviews existed — so the reviewer gets one canonical summary per round.
5. **Update PR description timestamp** via [`gh:pr-edit-body`](gh-cli-usages.md#gh-pr-edit-body), reusing the timestamp from step 4. Rewrite only the `🤖` line and verb (`initiated` → `refined`); preserve Summary + References.
6. **Refresh labels.** Follow `references/pr-labels.md` (no-op unless `<repo>` is `search-infra-connector`; refinement uses "current PR labels" so only new labels get added).
7. `git -C <repo> worktree remove <worktree-path>` (keep local branch).
8. Confirm: PR URL, new commit SHA, threads resolved (list them), threads left partially open, PR-level reviews acknowledged, summary comment URL, updated timestamp, newly applied labels (if any).

Return to SKILL.md § Step 5 — verify runs automatically as part of this same turn. Hand back to the main thread: PR number, PR URL, `<repo>`, new commit SHA, `<timestamp>` used in step 4, list of thread IDs FULLY resolved this round (partials excluded), summary-comment URL — verifier needs those literals ([verify.md § Boolean benchmarks](verify.md#boolean-benchmarks)).
