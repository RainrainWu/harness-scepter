# implement-issue checks and AI review

How to label pull requests for the AI review, watch their checks and the AI review after each push,
and loop until both are clean. Read this after opening or pushing, and again on every watch cycle.

## The label

- Use the AI review label the caller passed. Without one, look among the repository's labels for
  `ai-review` or `claude-review`, and then for one whose name or description names an AI review,
  stopping at the first step that finds any. Use exactly one match, and name it in the report so
  the caller can remember it. With none or several, watch the checks only, and ask the owner which
  label to use, naming the candidates.
- Add it to every pull request this run opens, right after opening.
- After each push to a pull request that already carries an AI review label (the label above,
  `ai-review` or `claude-review`), remove each such label and add it again, because adding it is
  what starts a new AI review on the new head, and its feedback starts the next cycle. A pull
  request without one keeps the labels it has.
- Never create a label, because labels belong to the repository's maintainers.

## Watching

- Watch every pull request of the stack that this run opened, pushed to or found still running, on
  its current head. Poll every 2 minutes.
- The AI reviewer is the automated account that reviews or comments after the label is applied or
  the head changes, together with any check run the label started. A bot that only reports a status
  or a link, such as coverage, a preview deployment or a ticket link, is not it.
- The AI review has started once one of its check runs is queued or it posts anything on the head.
  When it has not started 10 minutes after the label was added, remove the label and add it again,
  once more. When it still has not started 10 minutes later, ask the owner whether the label is
  right.
- The AI review has finished once its check runs on the head have completed and its review or
  comments for the head are posted, none still saying it is in progress.
- Investigate a failing check as soon as it fails, without waiting for the others: read its log and
  classify it with the failing-check rules in references/loop-rules.md. An in-scope failure enters
  the loop at once.
- Collect the AI review's comments only once it has finished, all together: its review bodies,
  inline threads and conversation comments on the head. A failing check run of the AI reviewer is
  part of the AI review, not a failing check: its comments are the items.
- Wait at most 45 minutes per head. When checks or the AI review still run after that, stop and
  report them as still running; a rerun resumes the watch.

## Each watch cycle

1. Wait until every check on each head and the AI review have finished, investigating each failure
   as it comes.
2. Take the in-scope failing checks and every AI review comment into the loop in
   references/loop-rules.md as pending items; its full local review runs before anything is pushed.
   When the AI review finishes while the loop runs, add its comments to the next round, so that one
   push answers both.
3. Push, remove and add again the AI review label each pull request carries, then reply, resolve
   and read back as references/branch-and-pr-conventions.md says, and start the next cycle on the
   new head.

Record each cycle in the loop state file: its heads, whether the label was added again on each, the
failing checks, and each AI review comment with how it was handled.

## Handling AI review comments

The implementation instance takes each comment as a pending item and judges it against the ticket,
the design spec and the repository:
- right and within the ticket: it fixes it;
- wrong, with evidence, or right but outside the ticket, proposing a follow-up ticket: it changes
  nothing and drafts the reply;
- a question: it answers in the code or the commit message; when neither the ticket, the spec nor
  the repository answers it, it drafts the question for the owner.

The round's review instance confirms or overturns each judgment, as references/loop-rules.md
describes. Never post a drafted reply that disagrees, because it speaks as the owner: put it to the
owner, with the choice between posting it and resolving the thread, or changing the code anyway.

## Done

- Done when, on every pull request's head, every check has passed, the AI review has finished with
  no new comment, and every AI review thread is resolved or put to the owner.
- Run at most as many watch cycles as the maximum number of rounds, then stop at the user gate
  with what remains.
- An out-of-scope failure, a check out of attempts and a check waiting on an approval stop the run
  as references/loop-rules.md describes.

## Asking the owner

- Keep working on everything an answer does not affect, then stop with every question at once.
- Ask each as one line of context, the question, the options with the recommended one first, and
  links to the pull request, thread or check.
- Ask only what the ticket, the design spec and the repository cannot answer.
