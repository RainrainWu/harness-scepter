---
name: subagent-permissions
description: "Sub-agents have an isolated permission context — settings.json permissions.allow does NOT propagate to them. Fix for Write/Edit: permissionMode: acceptEdits (camelCase) in agent frontmatter. Fix for Bash: scope the agent's tools list with Bash(prefix:*) entries, every pipeline segment included. Frontmatter loads at session start."
metadata:
  node_type: memory
  type: reference
  originSessionId: 8c3937ba-3d55-44de-9ab9-c021d0eebb7a
  modified: 2026-08-14T21:07:43.025Z
---

Sub-agents inherit the parent's **permission mode** but have an **isolated permission context**: project `settings.json` `permissions.allow` patterns do **not** propagate to them. In `default` mode a background sub-agent can't answer an approval prompt, so it gets denied and reports "I don't have permission to write…".

**Write/Edit fix:** add `permissionMode: acceptEdits` to the agent's YAML frontmatter (camelCase — not `permissions:`, not `permission-mode:`). Other values: `bypassPermissions`, `dontAsk`, `plan`. The path must be inside the working dir or `additionalDirectories` (9fin's `claude-workspace/.claude/settings.json` lists every sibling repo, so any 9fin path qualifies). Parent mode wins when stronger — a parent already in `acceptEdits`/`bypassPermissions` can't be overridden downward.

**Bash fix is different:** `acceptEdits` covers file edits and common filesystem commands only, not arbitrary Bash. Replace the bare `- Bash` entry in the agent's `tools:` list with scoped prefixes (`Bash(gh run view:*)`, `Bash(nine aws exec:*)`, …). **Every segment of a pipeline must be scoped** — a piped command is permission-checked as a whole, so `gh run view … | grep … | head -1` needs `Bash(grep:*)` and `Bash(head:*)` too, or the entire command is denied while non-piped calls still succeed. A sub-agent may over-report a single pipeline denial as "Bash is not permitted in this context" — don't take that at face value.

**Restart caveat:** agent files load at session start. Mid-session frontmatter edits have no effect until restart (agents created via `/agents` load immediately; file edits don't).

**Debugging checklist:** check frontmatter for `permissionMode`; confirm the path is in scope; restart before re-testing; don't bother adding `permissions.allow` globs for the sub-agent's benefit. Note this is orthogonal to [[bash-expansion-safety-checks]] — those hardcoded shell-shape checks fire regardless of any allowlist or permission mode.
