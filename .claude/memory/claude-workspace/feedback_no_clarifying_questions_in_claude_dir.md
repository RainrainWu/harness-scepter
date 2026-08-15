---
name: feedback-no-clarifying-questions-in-claude-dir
description: "When editing files under .claude/ (skills, agents, hooks, settings, rules), don't call AskUserQuestion for clarification — use judgment and proceed."
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 20dd2033-2a6e-4e27-89c8-d655c76f107f
---

# Don't ask clarifying questions while editing .claude/ config

When the active work is under `~/Repositories/9fin/claude-workspace/.claude/` (skills, agents, hooks, settings.json/local, rules, agent-memory), **do not** call `AskUserQuestion` to clarify approach, split scope, naming, file location, prompt style, etc. Use your judgment, make a reasonable choice, and proceed. If the choice turns out wrong, Rain will redirect — that round-trip is cheaper than pre-emptive clarification.

**Why:** Rain owns this configuration and wants iteration to be fast. Edits under `.claude/` are local, reversible via git, and low-risk. Pausing the work for an `AskUserQuestion` (especially when the user's preference is obvious from context, recent feedback, or repo conventions) is friction he doesn't want. He flagged this explicitly after I asked split-scope and wait-behavior questions during the skill refactors.

**How to apply:**

- Trigger whenever the path being edited starts with `/Users/rainwu/Repositories/9fin/claude-workspace/.claude/`.
- Do **not** apply this in sibling product repos (`search-infra-connector`, `document-extraction`, `chat-retrieval`, etc.) — those have higher stakes and `AskUserQuestion` is still appropriate for genuinely ambiguous design calls.
- Permission prompts for the tools themselves are already disabled by the project's `settings.json` allow list (`Edit(/.claude/**)`, `Write(/.claude/**)`). This memory is specifically about *Claude-initiated* clarification, not OS-level permission prompts.
- Acceptable exceptions: a destructive action (deleting an existing skill/agent), or a choice with a one-way consequence (renaming a published skill, removing a tool from an agent's allow list in a way that breaks a running workflow). In those cases, still confirm.
