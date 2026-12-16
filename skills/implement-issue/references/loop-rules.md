# implement-issue loop rules

How the implement and review loop runs. Read this before the first round.

## The stack

- The stack is the pull request branch with every open branch below and above it, where a branch
  is in it when its base is another's head; follow both directions to the end. A single branch is a
  stack of one. Order it from the bottom, the branch based on the default branch.
- The loop runs on the whole stack, and nothing in it is opened or pushed until every pull request
  in it passes. Never open a lower pull request early, such as to give the next one a base: the next
  branch is based on the lower branch itself.
- After a round changes a lower branch, merge it into each branch above it, never rebasing, before
  the review.

## Instances

- The implementation instance runs in implement mode for the whole run; continue it for every
  round, watch cycles included. Each round starts a new review instance in review mode, never the
  implementation instance resumed or forked.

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
2. Review: start a new review instance for the full local review below. It returns a verdict and
   each pull request's readiness, with its must-fix items, should-fix items and questions.
3. Decide: every must-fix item, should-fix item and question starts another round; the
   implementation instance fixes them all and answers each question from the ticket, the design
   spec or the repository, in the code or the commit message. A question none of them answers is a
   key trade-off with no clear winner: a user gate. A break of a repository convention that cites
   its precedent counts as must-fix here, whatever its impact, because this change is the owner's
   own and holds the strictest standard.
4. If the review instance edited anything, the round does not count: restore to the last commit
   every path `git status` shows changed since it, not only the files the review lists, because
   unlisted edits otherwise survive silently; then start a new review instance.

Record every round in the loop state file: the round number, each pull request's readiness and
findings, the check results, the attempts on each failing check, and the decisions made.

## The full local review

The same review a self review of an open pull request gets, run on the local branches before any
of them is opened or pushed. Give the review instance:
- every pull request of the stack on its own: its diff against its base branch, and its scope from
  the ticket (and design spec, if there is one): what it claims to change and which files it
  touches;
- the whole stack's diff against the default branch, as context only, so a change that only makes
  sense with another, or a later branch that undoes an earlier one, is visible;
- the results of the combined check that continuous integration runs, on each branch's head;
- this focus: the repository's own instructions, such as its CLAUDE.md files and contributing
  guide, as review criteria; every ticket requirement covered and nothing unrelated; tests for new
  behavior and fixes, with passing checks; readable names and structure; unexplained choices,
  missing context and leftover debugging code; style a configured linter or formatter enforces is
  skipped;
- the strictest standard, as for code the owner writes: a departure from what the repository
  already settled that cites its precedent is a finding whatever its impact; one about a split
  convention is a question;
- in a round a watch cycle started, each AI review comment with how the implementation instance
  judged it: fixed, rejected with evidence, outside the ticket, or a question; a judgment the review
  overturns is a must-fix item;
- the instruction to attribute each finding and question to the pull request whose diff introduced
  the line, the lowest one when it spans several, and to return each one's readiness.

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

- The loop passes only when the review finds nothing: every pull request of the stack has the
  readiness approve (no must-fix item, should-fix item or question, and every check passed), and
  the same combined check that continuous integration runs passes on every branch; one tool passing
  on its own is informational.
- Stop at the round limit. The limit counts the rounds of each pass through the loop, the first
  one or one a watch cycle starts; the history in the loop state file carries over to later runs.
