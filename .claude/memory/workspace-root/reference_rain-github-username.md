---
name: rain-github-username
description: "Rain's GitHub username is `rain-9fin`, not `rainwu` — use for `--assignee` and PR user lookups"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 4d472879-6766-4720-aedf-85b4b3613834
---

Rain's GitHub username is `rain-9fin`. His local shell user is `rainwu` (`/Users/rainwu/…`), which is what the workspace paths use — but that is NOT a valid GitHub handle.

**Where this matters:**
- `gh pr create --assignee rain-9fin …` — passing `rainwu` returns `could not assign user: 'rainwu' not found`.
- Any `gh api users/rainwu` / `gh pr create --reviewer rainwu` call would fail identically.
- PR review comments and issue mentions: `@rain-9fin`.

**How to apply:** whenever a 9fin-workspace skill or reference needs Rain's GitHub identity (assignee, reviewer, mention, user API lookup), use `rain-9fin`. Never derive the GitHub handle from the shell username. The `implement-issue` reference file at `claude-workspace/.claude/skills/implement-issue/references/new-implementation.md` was updated to reflect this — if it drifts back, restore `rain-9fin`.
