# implement-issue loop rules

How the implement and review loop runs. Read this before the first round.

## Instances

- The implementation instance runs in implement mode for the whole run; continue it for every
  round. Each round's new review instance runs in review mode.

## Before the first round

- Read the loop state file if it exists, and continue from it.
- When the pull request has merge conflicts, merge the base branch into the pull request branch
  yourself, never rebasing, and give the conflicts to the implementation instance as pending items.
- With no approved design spec, first ask the implementation instance, before it changes anything,
  to name the one to three decisions the change rests on, each with the alternatives it rejected
  and why, and the existing code it copies the pattern from. A decision with no precedent in the
  repository that is costly to reverse is a user gate; record the others in the loop state and the
  report.

## Each round

1. Implement: the implementation instance makes the change, or fixes the must-fix items from the
   last review together with its should-fix items. It runs the project's checks, including the
   combined check that continuous integration runs, and commits its work. Tell it never to push.
2. Review: start a new review instance with the ticket, the design spec if there is one, and the
   diff against the base branch. It returns a verdict (pass or changes required) and a list of
   must-fix items.
3. Decide: only must-fix items start another round. Should-fix items are fixed only in a round that
   runs anyway; any left when the loop ends go to the report. A break of a repository convention
   that cites its precedent counts as must-fix here, whatever its impact, because this change is
   the owner's own and holds the strictest standard; a question about a split convention does not.
4. If the review instance edited anything, the round does not count: restore to the last commit
   every path `git status` shows changed since it, not only the files the review lists, because
   unlisted edits otherwise survive silently; then start a new review instance.

Record every round in the loop state file: the round number, the must-fix items, the check results,
the attempts on each failing check, and the decisions made.

## Failing checks

- Classify each failing check before fixing it. In scope: this change causes it, or it can be
  fixed here without a new design decision or an unplanned dependency upgrade. Out of scope: it
  also fails on the base branch, is flaky or environmental, depends on another team's resource, or
  comes from a defect in a dependency.
- Only in-scope failures enter the loop; an out-of-scope failure is a user gate: return it with the
  evidence.
- Count the attempts on each check in the loop state, across runs. After two attempts on the same
  check, stop at the user gate instead of trying again, returning the evidence.
- A job waiting on an approval is not a failure. Approving it needs the owner's confirmation for
  that run: return its run, job, environment and link.

## Loop state file

Keep it at `.implement-issue/<ticket identifier>.md` in the root of the ticket's worktree. Add
`.implement-issue/` to the repository's `.git/info/exclude`, which its worktrees share, before
writing it, so it is never committed. Write it to assets/loop-state.schema.json, and update it
after every step, so that the run can resume after context compaction or a rerun.

## Stopping

- The loop passes when the review verdict is pass and the same combined check that continuous
  integration runs passes; one tool passing on its own is informational.
- Stop at the round limit. The limit counts the rounds of this run; the history in the loop state
  file carries over to later runs.
