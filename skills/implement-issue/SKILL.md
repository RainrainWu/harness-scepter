---
name: implement-issue
description: Takes a ticket to a qualified pull request by detecting its current state, then implementing it from scratch or addressing the feedback on its existing pull request, with code-maintainer implementing and reviewing in a loop until the change passes, and is always safe to rerun.
disable-model-invocation: true
effort: high
argument-hint: "<ticket-link-or-id> [max-rounds]"
---

# implement-issue

## Boundaries
- Never merge the pull request, never push to the default branch, and never rebase or force-push.
  Resolve conflicts by merging the base branch into the pull request branch.
- Open pull requests as drafts, and never mark one ready for review; the owner does that.
- Never change ticket fields; linking the pull request is enough.
- Do not wait for continuous integration. Failures come back as a later run.
- Keep loop state in a file that is never committed (exclude it through .git/info/exclude), so it
  survives context compaction.
- Delegate only to code-maintainer, at xhigh effort, starting a new review instance every round.
  Never resume or fork the implementation instance for review.

## Inputs
Provided by the caller:
- The ticket.
- Optionally, the maximum number of rounds. Default: 3.

## Process
1. Read the ticket and detect the state with references/state-detection.md: no pull request, a
   pull request with pending items (review comments, conflicts, failing checks), or none left.
2. Nothing left to do: report the status and stop; remove the ticket's worktree once merged.
3. Otherwise, check out the right branch in the ticket's own worktree and run the loop in
   references/loop-rules.md, using as input either the ticket, with its approved design spec if one
   is linked, or the pending items. Write the loop state to assets/loop-state.schema.json.
4. When the loop passes: open a new draft pull request, its body written to
   assets/pr-body.schema.json, or push to the existing one. Reply to and resolve each thread the
   change fully addressed, and acknowledge each review body it addressed, following
   references/branch-and-pr-conventions.md.
5. Read back every write, as references/branch-and-pr-conventions.md describes.
6. Ask the final implementation instance to update code-maintainer's memory once.
7. Write the report to assets/report.schema.json.

## User gates
Stop and return to the caller, the report's first line "Stopped: <the gate>" followed by what is
needed to continue, when:
- The working directory is not the ticket's repository, or the pull request branch cannot be
  checked out.
- A branch for the ticket exists on the remote without a pull request, and someone other than the
  owner created it: return the branch.
- The pull request has an unsubmitted review: its feedback may still change.
- The ticket is unclear or contradictory (including none or several Repository or Type of Changes
  boxes checked), or depends on unfinished work.
- The ticket needs a direct infrastructure change or a deployment outside continuous integration:
  return the exact commands for the owner.
- A key trade-off has no clear winner, the work would deviate from the approved design spec, or,
  with no approved spec, a decision has no precedent and is costly to reverse: return the options.
- A failing check is out of scope, or still fails after two attempts across runs: return it with
  the evidence. A check waiting on an approval is not a failure: return its run, job, environment
  and link for the owner to confirm.
- The loop has not converged after the maximum number of rounds: return the remaining must-fix
  items and what was tried.
- A review comment is a disagreement or needs discussion: draft a reply instead of posting it.

## References
- references/state-detection.md: read first, before checking anything out. It covers reading the
  ticket's template fields, finding the pull request and classifying its state.
- references/loop-rules.md: read before the first round. It sets how each round runs, where the
  loop state lives, how failing checks are handled, and when the loop stops.
- references/branch-and-pr-conventions.md: read before creating a branch or worktree, committing,
  opening a pull request or replying to a comment, and again before reading back the writes.
- assets/pr-body.schema.json: read before opening a pull request. It is the description.
- assets/loop-state.schema.json: read before writing the loop state file. It is its format.
- assets/report.schema.json: read before writing the report. It is the output format.
