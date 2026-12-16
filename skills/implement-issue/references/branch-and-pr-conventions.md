# implement-issue branch and pull request conventions

How to name branches and worktrees, write commits and pull requests, reply to review comments, and
read back writes. Read this before creating a branch or worktree, committing, opening a pull
request or replying to a comment, and again before reading back the writes.

## Worktrees

- Each ticket gets its own worktree on the ticket's branch, in `<repository>-worktrees/<ticket
  identifier>` next to the repository, so the caller's own checkout never changes.
- Reuse the ticket's worktree on every rerun, and remove it once its pull request has merged.

## Branches and commits

- Branch names include the ticket identifier, followed by a few words on the change.
- Create a new branch from the latest default branch, or, in a stack, from the branch below it.
- Commit messages are one line with no body: the change type, then what changed and why,
  referencing the ticket.
- The change type comes from the ticket's Type of Changes: feature → `feat`, fix → `fix`, docs →
  `docs`, style → `style`, refactor → `refactor`, test → `test`, build → `build`, others → `chore`.
- Where the repository's own conventions are stricter, follow them.

## Pull requests

- Open a pull request only after the loop passes for its whole stack, and never as a draft.
  Open a stack's pull requests from the bottom up, each on the branch below it as its base.
- The title is the change type, a colon, then the ticket title, such as `feat: Add retries to the
  export upload`.
- The description follows assets/pr-body.schema.json, including the ticket link; that link is the
  only connection the ticket needs. It holds the disclosure line, then exactly its two sections and
  nothing else: context that does not fit belongs in the commit messages or the review threads.

## Replies to review comments

- Reply to a thread the change fully addressed, pointing to the commit, then resolve the thread.
- Reply to a partly addressed thread with what remains, leave it open, and list it in the report.
- Acknowledge each review body the change addressed with a one-line comment pointing to the
  commit, and record the review in the loop state.
- Draft, never post, any reply that disagrees or opens a discussion.
- Before replying, check the thread for an earlier reply that points to the same commit, so that a
  rerun never posts twice.

## Reading back writes

After each write (the pull request, its description, a reply, a resolved thread, the ticket link),
read it back and record pass or fail in the report, without silently fixing a mismatch. When a
write fails or times out, read back before retrying, because it may have landed.
