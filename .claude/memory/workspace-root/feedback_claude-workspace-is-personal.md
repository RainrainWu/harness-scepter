---
name: claude-workspace-is-personal
description: "claude-workspace/ under ~/Repositories/9fin/ is the user's personal Claude config, not team-shared"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 323cb266-28bb-4d8b-8711-92dd45cfa90e
---

`~/Repositories/9fin/claude-workspace/` is **Rain's personal** Claude Code config repo. It is *not* shared with the wider 9fin team via version control, even though it has a git history.

**Why:** Rain explicitly corrected me when I framed agent prompts / docs with team-facing language like "tailor memories accordingly — no personal notes" and "shared with your team via version control."

**How to apply:**
- When editing files inside `claude-workspace/` (agents, skills, hooks, README, CLAUDE.md), write them for Rain alone. Personal preferences, idiosyncratic workflows, and personal memory entries are fine.
- Drop team-facing framing: don't say "the team," "your teammates," "tailor for the team," etc.
- Memory entries written under `claude-workspace/.claude/agent-memory/` can include personal notes about Rain's role, preferences, working style.
