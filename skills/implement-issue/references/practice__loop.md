# implement-issue loop practice

The rules the implement and review loop follows: the stack, the instances, the full local review,
failing checks and the loop state file. Read this with references/method__loop.md, before the first
round.

## The stack

- The stack is the pull request branch with every open branch below and above it, where a branch
  is in it when its base is another's head; follow both directions to the end. A single branch is a
  stack of one. Order it from the bottom, the branch based on the default branch.
- The loop runs on the whole stack, and nothing in it is opened or pushed until every pull request
  in it passes. Never open a lower pull request early, such as to give the next one a base: the next
  branch is based on the lower branch itself.

## Instances

- The implementation instance runs in implement mode for the whole run; continue it for every
  round, watch cycles included. Each round starts a new review instance in review mode, never the
  implementation instance resumed or forked.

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
