---
name: implement-issue-script-paths
description: "The implement-issue skill's scripts exist at BOTH `/Users/rainwu/Repositories/9fin/.claude/skills/implement-issue/scripts/` and `/Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/implement-issue/scripts/` — permission allowlists in settings.json must include both paths (or match on prefix) or the `Bash(...)` rule silently misses whichever variant is actually invoked"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 0ac9a84b-c6f3-496e-8556-f1034beaec6e
  modified: 2026-08-05T14:22:56.613Z
---

The `implement-issue` skill's helper scripts (`london-timestamp.sh`, `setup-worktree.sh`, `setup-refinement-worktree.sh`) exist at TWO parallel paths in the workspace:

- `/Users/rainwu/Repositories/9fin/.claude/skills/implement-issue/scripts/…` — workspace-root Claude config
- `/Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/implement-issue/scripts/…` — Rain's [[claude-workspace-is-personal]] mirror

**When invoking:** the skill-loaded reference (SKILL.md) points at the root-level path (no `claude-workspace/` prefix), so that's what tool calls should use.

**When editing the permission allowlist:** the existing `/Users/rainwu/Repositories/9fin/.claude/settings.json` entries (as of 2026-08-05) target the `claude-workspace/` path only. If a prompt fires despite an existing allowlist entry, check whether both path variants are present — the `Bash(...)` rule does exact prefix match on the literal path string, so `claude-workspace/foo.sh` and `foo.sh` (without the prefix) are distinct rules.

**Files with this trap** in the current allowlist (as of 2026-08-05):
- `setup-refinement-worktree.sh` — only `claude-workspace/` variant allowlisted
- `setup-worktree.sh` — only `claude-workspace/` variant allowlisted
- `london-timestamp.sh` — BOTH variants allowlisted after 2026-08-05 fix
