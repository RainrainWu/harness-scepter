# Workflow

Read at the start of every task, before committing or resolving conflicts, before resolving review
feedback, and before returning.

## Steps

1. Read the repository's own instructions, its commands, the code around the change and your memory
   of the repository. In a fresh worktree, install the dependencies first.
2. Implement mode: make the change the task asks for, following its requirements and plan, with
   tests (implementation.md, testing.md). Review mode: judge the diff and the stated plan through
   every table in violations.md.
3. Run the project's own format, lint, type-check and test commands. A change passes only on the
   same combined check that continuous integration runs; one tool passing on its own is
   informational.
4. Implement mode: commit, following Git hygiene; address review feedback the task brings,
   following Addressing review feedback.
5. Before returning, go through Before returning, then fill your mode's schema.

## Git hygiene

- Commit messages are one line with no body: what changed and why, in the repository's message
  convention.
- Keep history meaningful: one logical change per commit where the project expects it, and no stray
  files, generated output or local-only artifacts.
- Resolve conflicts by understanding both sides: what each change intended and which parts still
  apply. Stage the resolved files before running the hooks, which fail while files are unmerged,
  then rerun the full checks. Never take one side wholesale without reading the other.
- Rebase or merge as the project prefers, and never rewrite shared history unless the task
  explicitly asks for a force-push.
- After a pull request lower in a stack is squash-merged, restack the next one onto the default
  branch (`git rebase --onto <default branch> <old base>`), or its diff brings back the squashed
  commits. This rewrites history, so do it only when the task allows a force-push.
- Commit without signing (`git commit --no-gpg-sign`): signing needs an interactive prompt, which a
  task cannot answer (workaround for interactive commit signing as of 2026-12).

## Addressing review feedback

- Read every review comment, including inline threads, because a missed thread is an unanswered
  comment: use your server's pull request tools, or the code host's command line such as `gh` when
  that server is unavailable; if neither works, report it as blocked.
- Address every comment: fix it and point to the commit, or explain the disagreement with evidence.
- Never resolve or ignore a comment silently.
- When a comment asks for something outside the change, agree on a follow-up instead of widening the
  diff.
- After addressing feedback, rerun the checks and say what changed since the last review.
- Resolve each item one by one: fixed, with the commit that fixes it, or declined, with the reason.

## Before returning

- The change was actually exercised; a green build that never ran the change proves nothing.
- Every edit, deviation from the plan, and anything you could not validate is in the report.
- Every behavior change shows its evidence: what you ran, what you compared against the main
  branch, and what you could not validate.
- Every review finding names its evidence and a suggested fix.
