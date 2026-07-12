# PR refinement path (existing PR)

Entered when an open PR already exists for the ticket. The main thread has already completed: ticket selection, PR discovery (with PR number, URL, repo, branch name), and ticket + Sentry context read.

## R1 — Fetch outstanding review threads

Source of truth is **thread resolution state**, not timestamps. Timestamp-based cursors silently drop earlier comments when reviewer and PR-body timestamps use different timezone formats (a `Z` value string-compares less than a `+01:00` value at the same wall-clock offset). Query GraphQL for every unresolved review thread on the PR:

```bash
gh api graphql -f query='
query {
  repository(owner: "9fin", name: "<repo>") {
    pullRequest(number: <number>) {
      reviewThreads(first: 100) {
        nodes {
          id
          isResolved
          comments(first: 20) { nodes { databaseId author { login } path line body } }
        }
      }
    }
  }
}'
```

Filter to `isResolved == false`. Every unresolved thread is a task that must be addressed this round. Also fetch PR-level review bodies (`gh api repos/9fin/<repo>/pulls/<number>/reviews`) — top-level reviews have no thread state, so treat any reviewer body that hasn't been explicitly acknowledged in a prior round as outstanding.

Surface outstanding feedback grouped by file/thread — thread `id` (needed for `resolveReviewThread` in R6), first-comment `databaseId` (needed for `/replies` in R6), path/line, and each comment body. If every thread is resolved and no PR-level reviews are outstanding, tell the user and offer to run the pr-initiation flow or stop.

## R2 — Set up worktree from existing branch

Invoke the bundled script — it fetches origin and adds a worktree tracking the existing `origin/<branch-name>`:

```bash
bash /Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/implement-issue/scripts/setup-refinement-worktree.sh <repo> <branch-name>
```

Substitute `<repo>` / `<branch-name>` with literal values before running — the outer command must have no `$VAR` / `$(...)`. Read `WT=<path>` from stdout and use that literal path in every subsequent command.

## R3 — Implement fixes (code-implementor, foreground)

Spawn **`code-implementor`** with: repo, branch name, worktree path (already created — instruct it to **skip Step 1** of the implementer brief), **every unresolved thread from R1** as the plan (each thread = a task to address, in full — do not cherry-pick), full ticket context. It addresses every thread, runs Makefile checks, stages — same return contract as the implementer brief.

Show the diff of new changes (`git -C <worktree> diff --staged`) and proceed to R4.

## R4 — Verify (quality-inspector, foreground)

Same as pr-initiation Phase 3 — review staged changes for correctness, security, test coverage. Append quality report.

**If verify surfaces any concerns, loop back to R3** with the findings as fix scope (implementor skips worktree setup; stages on top of existing changes). Then re-run R4. R5 is only reached once verify returns **✅ Ready to ship**.

## R5 — Gate

`AskUserQuestion` (`header: "Push"`): **Push** (PR auto-updates) · **Commit, don't push** · **Refine** (re-run R3) · **Discard** (drop worktree + local branch).

## R6 — Commit, push, reply, resolve, update PR

1. `git -C <worktree> -c commit.gpgsign=false commit -m "fix: <TICKET-ID> address review feedback"`
2. `git push origin <branch-name>` — PR auto-updates with new commit.
3. **Reply + resolve every addressed thread.** For each unresolved thread the implementer addressed this round, do BOTH:
   ```bash
   # Reply with the SHA (use the thread's FIRST comment databaseId)
   gh api repos/9fin/<repo>/pulls/<number>/comments/<first-comment-databaseId>/replies \
     -f body="Addressed by Rain's Claude agent in commit <short-sha>."

   # Resolve the thread
   gh api graphql -f query='mutation { resolveReviewThread(input: {threadId: "<thread-id>"}) { thread { isResolved } } }'
   ```
   **Partial address:** if only part of a thread's feedback was applied (e.g. a nested reply asked for two things and only one was done), post the reply but do **not** resolve — leave the thread open for the next round and note the remaining item in the confirmation.
4. **Post refinement summary comment.** Capture the timestamp once — `bash /Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/implement-issue/scripts/london-timestamp.sh` — and reuse it in this step and step 5. Post a single PR-level comment via `gh pr comment <number> --repo 9fin/<repo> --body "<body>"` with body:

   ```markdown
   > 🤖 This PR was refined by Rain's Claude agent at <timestamp>

   Addressed **<N> comments** in commit <short-sha>.
   ```

   `<N>` = total review items addressed this round = (fully-resolved threads) + (partially-addressed threads) + (PR-level reviews acknowledged). Count threads/reviews as the unit, not individual comments within a thread. This comment always fires — even when only threads were addressed and no PR-level reviews existed — so the reviewer has one canonical summary per round.

5. **Update PR description timestamp.** Reuse the timestamp captured in step 4, then replace the `🤖` line in the PR body:
   ```bash
   gh pr edit <number> --repo 9fin/<repo> \
     --body "<body with updated line: '> 🤖 This PR was refined by Rain's Claude agent at <timestamp>.'>"
   ```
   Preserve the rest of the PR body (Summary, References) — only update the timestamp line and the verb (initiated → refined).
6. **Refresh labels.** Follow `references/pr-labels.md` (repo-guarded — no-op unless `<repo>` is `search-infra-connector`; refinement path uses the "current PR labels" step so only new labels get added).
7. `git -C <repo> worktree remove <worktree-path>` (keep local branch).
8. Confirm: PR URL, new commit SHA, threads resolved (list them), any threads left partially open, PR-level reviews acknowledged, summary comment URL, updated timestamp, newly applied labels (if any).

Return to SKILL.md § Step 5 — verify runs automatically (no user prompt) as part of this same turn. Capture and hand back to the main thread: PR number, PR URL, `<repo>`, new commit SHA, the `<timestamp>` used in R6 Step 4, the list of thread IDs FULLY resolved this round (partials are excluded), and the summary-comment URL — the verifier needs those literals ([verify.md § Boolean benchmarks](verify.md#boolean-benchmarks)).
