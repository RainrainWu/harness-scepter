# Verification (implement-issue)

Step 5 of `/implement-issue`. **Runs unconditionally whenever Step 4 mutated the PR** — pr-initiation § Commit step 5 (draft PR opened), pr-refinement R6 (new commit pushed / PR body edited / threads resolved), or resolve-conflict RC6 (merge commit pushed / PR body edited). No gate, no user prompt — verify is part of the same turn as the PR write. **Boolean-only.** Every check is a single ✅ or ❌ line — no diffs, no verbose reasons. Read-only against GitHub: never re-push, never resolve threads, never edit the PR. Reporting IS the whole point of this step.

## When it fires
- Any PR write happened this turn: `gh:create-draft-pr`, `git push` to an existing PR branch, `gh:pr-edit-body`, `gh:reply-to-thread`, `gh:resolve-thread`, `gh:pr-comment`, or a label change. Once any of those succeed → verify runs.
- Skipped ONLY when the delegated path aborted before any PR write (blocked, discarded, or the user picked "commit don't push" at the gate). In that case the delegated path itself is responsible for saying nothing was pushed — Step 5 stays silent.

## Read calls
All three paths hit [`gh:pr-view`](gh-cli-usages.md#gh-pr-view). Refinement additionally reads thread state via [`gh:review-threads`](gh-cli-usages.md#gh-review-threads), filtered to the thread IDs listed as FULLY resolved this round. Resolve-conflict does NOT touch thread state (merge rounds address no threads).

## Boolean benchmarks
### pr-initiation path (7 checks)
1. **PR exists** — `gh pr view` returns a URL matching `9fin/<repo>#<number>`.
2. **PR is draft** — `isDraft == true`.
3. **Branch name** — `headRefName` starts with `<TICKET-ID>-`.
4. **Initiation timestamp** — body contains the literal line `> 🤖 This PR was initiated by Rain's Claude agent at <captured-timestamp>.` (verb=initiated).
5. **Head commit** — last entry in `commits[]` `.oid` starts with the SHA captured at § Commit step 1.
6. **Assignee** — `assignees[].login` contains `rain-9fin`.
7. **Body shape** — see § Body shape below.
### pr-refinement path (6 checks)
1. **New commit landed** — the SHA captured from R6 Step 1 appears in `commits[].oid`.
2. **Refinement timestamp** — body contains `> 🤖 This PR was refined by Rain's Claude agent at <captured-timestamp>` (verb=refined; the initiation line was replaced, not appended).
3. **Threads resolved** — every thread ID passed in (fully-resolved-this-round) has `isResolved == true` in the current GraphQL read. Partially-addressed threads are exempt — they were expected to stay open.
4. **Summary comment posted** — the summary-comment URL captured from R6 Step 4 resolves to a real comment (200 from [`gh:comment-exists`](gh-cli-usages.md#gh-comment-exists)).
5. **Labels refreshed** — `search-infra-connector` only: labels applied in R6 Step 6 now appear in `.labels[].name`. Other repos → mark `⤼ n/a` and don't count it in the totals.
6. **Body shape** — see § Body shape below.
### resolve-conflict path (6 checks)
1. **Merge commit landed** — the SHA captured from RC6 Step 1 appears in `commits[].oid`, and `git show --stat` on it reports **two parents** (merge commit shape).
2. **Reconciliation timestamp** — body contains `> 🤖 This PR was reconciled by Rain's Claude agent at <captured-timestamp>` (verb=reconciled; the initiation/refinement line was replaced, not appended).
3. **Threads resolved** — `⤼ n/a` on every reconcile round (merges address no threads). Don't count in the totals.
4. **Summary comment posted** — the summary-comment URL captured from RC6 Step 3 resolves to a real comment (200 from [`gh:comment-exists`](gh-cli-usages.md#gh-comment-exists)).
5. **Labels refreshed** — as refinement check 5, for the labels applied in RC6 Step 5.
6. **Body shape** — see § Body shape below.
### Body shape
Runs on all three paths, and fails on your own output more often than anything else here — the pull to add "just one more useful note" is constant. Read the body back from `gh pr view --json body` and check **all** of:
- Exactly **two** `##` headings: `Summary` and `References`, in that order.
- **At most 3** bullets under each.
- **No loose prose** between the `🤖` line and `## Summary`, between the two sections, or after `## References` — the only trailing content allowed is the `🤖 Generated with [Claude Code]` attribution line.
- No other heading of any level. "Notes for reviewer", "Post-merge actions", "Why <file> is in here", "Still suspended", "How to test" — all fail this check.

An auto-generated block a bot appended (e.g. `<!-- CURSOR_SUMMARY -->`) is **not** ours and does not fail the check — leave it alone. ❌ here means the body was written wrong, so say what to delete. Do not silently fix it and report ✅ — verify is read-only, and the point is that the next body gets written correctly.

## Report block
Rendered after the delegated path's confirmation, before end of turn. Trailing summary line: all ✅ (n/a excluded) → `PR verified.`; any ❌ → `<K>/<N> checks failed — inspect above.`
```markdown
### Verification
- **PR exists** ✅ https://github.com/9fin/<repo>/pull/<n>
- **PR is draft** ✅
- **Branch name** ✅ DOCS-1049-support-partial-updates
- **Head commit** ✅ abc1234
- **Assignee** ✅ rain-9fin
- **Body shape** ✅
```

## Failure modes
| Situation | Action |
|---|---|
| Delegated path returned no PR URL (blocked / discarded / "commit don't push") | Skip Step 5 entirely — nothing was mutated; the delegated path already reported that state |
| `gh:pr-view` errors | Mark the affected check `❌ read failed: <error>`; run the checks that don't depend on that read |
| GraphQL thread read errors (refinement) | Mark `Threads resolved` `❌ read failed`; run the other checks |
| Merge commit lacks two parents (resolve-conflict) | Mark `Merge commit landed` `❌` — a fast-forward slipped in where a merge commit was expected; RC3's `--no-ff` was bypassed |
| A check needs a context value the delegate didn't capture (e.g. missing summary-comment URL) | Mark the check `❌ context missing`; report — do NOT auto-recover |
| Verification finds mismatches | Report only; do NOT re-run pushes, re-resolve threads, or edit the PR body — the reporting is the whole point |
| All applicable checks ✅ | Emit report block + `PR verified.` |
