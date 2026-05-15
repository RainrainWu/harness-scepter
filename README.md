# claude-workspace

Shared Claude Code configuration for the 9fin polyrepo workspace at `~/Repositories/9fin/`.

## What lives here

- `CLAUDE.md` — workspace-level guidance loaded when Claude runs from this directory.
- `.claude/settings.json` — project settings: `additionalDirectories` (so Claude can read/edit the sibling repos), permission allowlist, env vars.
- `.claude/skills/` — team-shared skills available across all 9fin repos.
- `.claude/hooks/` — shell scripts wired into Claude lifecycle events via `settings.json`.

The routing index for the workspace (which subdir does what) lives in `../CLAUDE.md` at the parent dir; this repo's `CLAUDE.md` is loaded *in addition* when Claude runs from here.

## Two ways to launch Claude

Pick based on the task:

| Task                                             | Launch from                       | Why                                                                                          |
| ------------------------------------------------ | --------------------------------- | -------------------------------------------------------------------------------------------- |
| Cross-cutting work touching multiple 9fin repos  | `~/Repositories/9fin/claude-workspace/` | Picks up `additionalDirectories` + shared skills + shared hooks.                            |
| Focused work inside one sub-repo (e.g., `9app/`) | that sub-repo                     | Picks up that repo's own `CLAUDE.md`, `.claude/settings.json`, and tighter permission scope. |

The parent `~/Repositories/9fin/CLAUDE.md` is auto-loaded in both cases (because it's the cwd or an ancestor).

## Adding a skill

Create `.claude/skills/<skill-name>/SKILL.md` with frontmatter. See https://docs.claude.com/en/docs/claude-code/skills for the format.

## Adding a hook

1. Drop the script in `.claude/hooks/<name>.sh` and `chmod +x` it.
2. Wire it into the relevant event (e.g., `PostToolUse`, `Stop`) in `.claude/settings.json`.

## Personal overrides

Personal settings go in `.claude/settings.local.json` (gitignored). Don't commit them.
