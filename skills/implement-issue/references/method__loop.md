# implement-issue loop

Every step of the implement and review loop, and of the watch after a pull request is opened or
pushed, in order. Read this before the first round, and again at each watch cycle. The rules the
steps follow are in references/practice__loop.md and references/practice__watch.md.

## Before the first round

1. Read the loop state file if it exists, and continue from it.
2. When the pull request has merge conflicts, merge the base branch into the pull request branch
   yourself, never rebasing, and give the conflicts to the implementation instance as pending items.
3. With no approved design spec, ask the implementation instance, before it changes anything, to
   name the one to three decisions the change rests on, each with the alternatives it rejected and
   why, and the existing code it copies the pattern from. A decision with no precedent in the
   repository that is costly to reverse is a user gate; record the others in the loop state and the
   report.

## Each round

1. Implement: the implementation instance makes the change, or fixes the must-fix items from the
   last review together with its should-fix items. It runs the project's checks, including the
   combined check that continuous integration runs, and commits its work with the commit messages
   references/communication__pull-requests.md sets. Tell it never to push.
2. After a round changes a lower branch of the stack, merge it into each branch above it, never
   rebasing.
3. Review: start a new review instance for the full local review. It returns a verdict and each pull
   request's readiness, with its must-fix items, should-fix items and questions.
4. If the review instance edited anything, the round does not count: restore to the last commit
   every path `git status` shows changed since it, not only the files the review lists, because
   unlisted edits otherwise survive silently; then start a new review instance.
5. Decide: every must-fix item, should-fix item and question starts another round; the
   implementation instance fixes them all and answers each question from the ticket, the design
   spec or the repository, in the code or the commit message. A question none of them answers is a
   key trade-off with no clear winner: a user gate. A break of a repository convention that cites
   its precedent counts as must-fix here, whatever its impact, because this change is the owner's
   own and holds the strictest standard.
6. Record the round in the loop state file: the round number, each pull request's readiness and
   findings, the check results, the attempts on each failing check, and the decisions made.

## Each watch cycle

1. Wait until every check on each head and the AI review have finished, investigating each failing
   check as soon as it fails.
2. When every check passed, the AI review finished with no new comment, and every AI review thread
   is resolved or put to the owner, the watch is done.
3. Otherwise take the in-scope failing checks and every AI review comment into a new pass of the
   loop, from its first round, as pending items; its full local review runs before anything is
   pushed. When the AI review finishes while the loop runs, add its comments to the next round, so
   that one push answers both.
4. Push, remove and add again the AI review label each pull request carries, then reply, resolve and
   read back as references/practice__pull-requests.md says.
5. Record the cycle in the loop state file: its heads, whether the label was added again on each,
   the failing checks, and each AI review comment with how it was handled. Start the next cycle on
   the new head.

## Stopping

- The loop passes only when the review finds nothing: every pull request of the stack has the
  readiness approve (no must-fix item, should-fix item or question, and every check passed), and
  the same combined check that continuous integration runs passes on every branch; one tool passing
  on its own is informational.
- Stop at the round limit. The limit counts the rounds of each pass through the loop, the first
  one or one a watch cycle starts; the history in the loop state file carries over to later runs.
- Run at most as many watch cycles as the maximum number of rounds, then stop at the user gate with
  what remains.
- An out-of-scope failure, a check out of attempts, a check waiting on an approval, and checks or an
  AI review still running after the wait stop the run, as references/practice__loop.md and
  references/practice__watch.md describe.
- Keep working on everything an answer does not affect, then stop with every question for the
  owner at once, asked as references/communication__pull-requests.md says.
