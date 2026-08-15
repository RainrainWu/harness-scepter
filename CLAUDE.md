# CLAUDE.md (workspace)

This file is loaded when Claude Code runs from `~/Repositories/9fin/claude-workspace/`. The polyrepo routing index lives in `../CLAUDE.md` (auto-loaded as ancestor).

## When you're in this directory

You have access to every sibling repo under `~/Repositories/9fin/` via `additionalDirectories` in `.claude/settings.json`. Use this for cross-cutting work — e.g., a change that spans `chat-retrieval/` and `search-infra-connector/`. For work that stays inside one repo, prefer launching Claude from that repo instead, so its own `CLAUDE.md` and permission scope apply.

## Editing this repo itself

This is a meta-repo: skills, hooks, and shared settings only. Don't put product code here. When the user asks to "add a skill" or "wire up a hook" for the team, the change goes here.

## Memory lives here — via symlinks, deliberately

All Claude memory for this workspace is stored in this repo so it is versioned and recoverable:

- **`.claude/agent-memory/<agent>/`** — subagent memory. This is the **only** location; every agent definition writes here by absolute path, and repo scoping is done with `metadata.repo` in a memory's frontmatter, **not** by per-repo directories. Don't recreate `agent-memory/` inside a sibling repo — a tree there is orphaned (nothing reads it) and will silently drift.
- **`.claude/memory/<slug>/`** — the main session's own memory, one subdirectory per project slug (`workspace-root`, `claude-workspace`, `search-infra-connector`).

The harness reads session memory from `~/.claude/projects/<slug>/memory/`, so each of those paths is a **symlink** into `.claude/memory/<slug>/` here. **Do not replace a symlink with a real directory** — that forks memory into two copies, and the one the harness reads stops being the one under version control. Verify with `ls -ld ~/.claude/projects/*/memory`.

Each memory is one fact: frontmatter (`name`, `description`, `metadata.type` = user/feedback/project/reference) plus a one-line pointer in that directory's `MEMORY.md`. Cross-reference with `[[name]]` using the target's `name:` slug — not its filename, which uses a different separator convention in places.

## Authoring rules (read before writing skills)

When creating a new skill in `.claude/skills/` — or making non-trivial changes to an existing one (new triggers, restructuring instructions, adding allowed-tools) — **first consult the official Anthropic skill-authoring guide** at:

- [.claude/rules/the-complete-guide-to-building-skills-for-claude.md](.claude/rules/the-complete-guide-to-building-skills-for-claude.md)

Read it via the `Read` tool (text extracted from Anthropic's official PDF). Match the frontmatter shape, trigger-description style, and instruction structure shown in the guide; deviate only with a stated reason. Small tweaks (typo fixes, lint cleanup, tightening one bullet) don't need a re-read.

The `.claude/rules/` directory is the home for reference docs that govern *how* we author things in this repo. Add more reference PDFs / markdown here as the team adopts more guidance.
