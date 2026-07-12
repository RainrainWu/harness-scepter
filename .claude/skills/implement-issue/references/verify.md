# Verification (implement-issue)

Step 5 of `/implement-issue`. **Runs unconditionally whenever Step 4 mutated the PR** — pr-initiation Step 8 (draft PR opened) or pr-refinement R6 Step 8 (new commit pushed / PR body edited / threads resolved). No gate, no user prompt — verify is part of the same turn as the PR write.

**Boolean-only.** Every check is a single ✅ or ❌ line — no diffs, no verbose reasons. Read-only against GitHub — never re-push, never resolve threads, never edit the PR. Reporting IS the whole point of this step.

## When it fires

- Any PR write happened this turn: `gh pr create`, `git push` to an existing PR branch, `gh pr edit`, comment reply, `resolveReviewThread` mutation, or label change. Once any of those succeed → verify runs.
- Skipped ONLY when the delegated path aborted before any PR write (blocked, discarded, or the user picked "commit don't push" at the gate). In that case the delegated path itself is responsible for saying nothing was pushed — Step 5 stays silent.

## Read calls

Both paths hit `gh pr view`:

```bash
gh pr view <number> --repo 9fin/<repo> --json url,state,isDraft,body,headRefName,commits,labels
```

Refinement additionally reads review-thread state via the same GraphQL query used in [pr-refinement.md § R1](pr-refinement.md#r1--fetch-outstanding-review-threads); filter to the thread IDs listed as FULLY resolved this round.

## Boolean benchmarks

### pr-initiation path (5 checks)

1. **PR exists** — `gh pr view` returns a URL matching `9fin/<repo>#<number>`.
2. **PR is draft** — `isDraft == true`.
3. **Branch name** — `headRefName` starts with `<TICKET-ID>-`.
4. **Initiation timestamp** — PR body contains the literal line `> 🤖 This PR was initiated by Rain's Claude agent at <captured-timestamp>.` (verb=initiated).
5. **Head commit** — last entry in `commits[]` `.oid` starts with the SHA captured from Step 8.

### pr-refinement path (5 checks)

1. **New commit landed** — the SHA captured from R6 Step 1 appears in `commits[].oid`.
2. **Refinement timestamp** — PR body contains `> 🤖 This PR was refined by Rain's Claude agent at <captured-timestamp>` (verb=refined; the initiation line was replaced, not appended).
3. **Threads resolved** — every thread ID passed in (fully-resolved-this-round) has `isResolved == true` in the current GraphQL read. Partially-addressed threads are exempt (they were expected to stay open).
4. **Summary comment posted** — the summary-comment URL captured from R6 Step 4 resolves to a real comment (200 from `gh api repos/9fin/<repo>/issues/comments/<id>`).
5. **Labels refreshed** — `search-infra-connector` only: labels applied in R6 Step 6 now appear in `.labels[].name`. Non-search-infra-connector repos → mark this check `⤼ n/a` and don't count it in the totals.

## Report block

Rendered after the delegated path's confirmation, before end of turn:

```markdown
### Verification
- **PR exists** ✅ https://github.com/9fin/<repo>/pull/<n>
- **PR is draft** ✅
- **Branch name** ✅ DOCS-1049-support-partial-updates
- **Initiation timestamp** ✅
- **Head commit** ✅ abc1234
```

Trailing summary line:

- All ✅ (n/a excluded) → `PR verified.`
- Any ❌ → `<K>/<N> checks failed — inspect above.`

## Failure modes

| Situation | Action |
|---|---|
| Delegated path returned no PR URL (blocked / discarded / "commit don't push") | Skip Step 5 entirely — nothing was mutated; the delegated path already reported that state |
| `gh pr view` errors | Mark the affected check `❌ read failed: <error>`; run the checks that don't depend on that read |
| GraphQL thread read errors (refinement) | Mark `Threads resolved` `❌ read failed`; run the other checks |
| A check needs a context value the delegate didn't capture (e.g. missing summary-comment URL) | Mark the check `❌ context missing`; report — do NOT auto-recover |
| Verification finds mismatches | Report only; do NOT re-run pushes, re-resolve threads, or edit the PR body — the reporting is the whole point |
| All applicable checks ✅ | Emit report block + `PR verified.` |
