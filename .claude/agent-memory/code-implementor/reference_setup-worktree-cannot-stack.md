---
name: setup-worktree-cannot-stack
description: implement-issue's setup-worktree.sh always branches from origin/<default>; a stacked PR needs a manual `git worktree add` from the parent branch
metadata:
  type: reference
---

`claude-workspace/.claude/skills/implement-issue/scripts/setup-worktree.sh` hardcodes `origin/<default>` as the base. When the caller says "stacked on #N, branch from origin/<parent>", replicate it by hand: `git -C <repo> fetch origin`, `git -C <repo> ls-remote --heads origin <branch>` (must be empty), then `git -C <repo> worktree add <wt> -b <branch> origin/<parent>`.

That form auto-sets the upstream to the parent branch, so a later bare `git push` would push onto the parent. Run `git -C <wt> branch --unset-upstream` straight after.
