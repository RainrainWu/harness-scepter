# Git hygiene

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
  task cannot answer.
