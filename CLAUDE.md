# CLAUDE.md (workspace)

This file is loaded when Claude Code runs from `~/Repositories/9fin/claude-workspace/`. The polyrepo routing index lives in `../CLAUDE.md` (auto-loaded as ancestor).

## When you're in this directory

You have access to every sibling repo under `~/Repositories/9fin/` via `additionalDirectories` in `.claude/settings.json`. Use this for cross-cutting work — e.g., a change that spans `llm/`, `chat-retrieval/`, and `search-infra-connector/`. For work that stays inside one repo, prefer launching Claude from that repo instead, so its own `CLAUDE.md` and permission scope apply.

## Editing this repo itself

This is a meta-repo: skills, hooks, and shared settings only. Don't put product code here. When the user asks to "add a skill" or "wire up a hook" for the team, the change goes here.
