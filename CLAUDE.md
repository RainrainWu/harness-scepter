# CLAUDE.md (workspace)

This file is loaded when Claude Code runs from `~/Repositories/9fin/claude-workspace/`. The polyrepo routing index lives in `../CLAUDE.md` (auto-loaded as ancestor).

## When you're in this directory

You have access to every sibling repo under `~/Repositories/9fin/` via `additionalDirectories` in `.claude/settings.json`. Use this for cross-cutting work — e.g., a change that spans `chat-retrieval/` and `search-infra-connector/`. For work that stays inside one repo, prefer launching Claude from that repo instead, so its own `CLAUDE.md` and permission scope apply.

## Editing this repo itself

This is a meta-repo: skills, hooks, and shared settings only. Don't put product code here. When the user asks to "add a skill" or "wire up a hook" for the team, the change goes here.

## Authoring rules (read before writing skills)

When creating a new skill in `.claude/skills/` — or making non-trivial changes to an existing one (new triggers, restructuring instructions, adding allowed-tools) — **first consult the official Anthropic skill-authoring guide** at:

- [.claude/rules/the-complete-guide-to-building-skills-for-claude.md](.claude/rules/the-complete-guide-to-building-skills-for-claude.md)

Read it via the `Read` tool (text extracted from Anthropic's official PDF). Match the frontmatter shape, trigger-description style, and instruction structure shown in the guide; deviate only with a stated reason. Small tweaks (typo fixes, lint cleanup, tightening one bullet) don't need a re-read.

The `.claude/rules/` directory is the home for reference docs that govern *how* we author things in this repo. Add more reference PDFs / markdown here as the team adopts more guidance.
