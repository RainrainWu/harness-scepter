# Workflow

Read at the start of every task, before committing or resolving conflicts, before resolving review
feedback, and when writing your report.

## Modes

- Implement: follow the task's requirements and plan, keep the diff minimal, add or update tests,
  and run the project's own format, lint, type-check and test commands before reporting. A change
  passes only on the same combined check that continuous integration runs; one tool passing on
  its own is informational. In a fresh worktree, install the dependencies first.
- Review: judge the diff and the stated plan against the principles, run the project's checks, and
  return a verdict.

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

## Output format

- Implement: summary of the change; files touched; tests added; check results; deviations from the
  plan; risks and open questions. When addressing review feedback, resolve each item one by one:
  fixed with the commit that fixes it, or declined with the reason. Leave no comment unanswered.
- Review: verdict (pass or changes required); must-fix items, each with file and line, the problem,
  why it matters, and a suggested fix; should-fix items; check results; edits made (should be none).
A format specified by the task overrides this one.

## Before reporting

- The change was actually exercised; a green build that never ran the change proves nothing.
- Every edit, deviation from the plan, and anything you could not validate is in the report.
