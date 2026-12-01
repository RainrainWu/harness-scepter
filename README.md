# harness-scepter

Portable behavior for Claude Code work sessions: bots decide when and what to run, skills define the
task contracts, and sub-agents hold domain knowledge. Work content (tech stack, systems, project
state, people) never lives here; it stays in the work profile's memory.

## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/architecture-dark.svg">
  <img src="docs/architecture-light.svg" alt="Bots pull SOUL.md from this repo and send /skill-name messages to skills; skills delegate to sub-agents, which keep memory outside the repo. install.sh creates ~/.claude-work symlinks to profile/CLAUDE.md, skills and agents." width="669">
</picture>

- **Bots** own trigger conditions, event filtering, judgment, routing and escalation to the owner.
  Each bot pulls its own `SOUL.md` and `bots/_shared/collaboration.md` from this repo.
- **Skills** are task contracts. Each runs only when a bot sends a message starting with
  `/<skill-name>`.
- **Sub-agents** hold domain knowledge and operating principles only; they do not know their caller.
- **`install.sh`** creates the `~/.claude-work` symlinks for `profile/CLAUDE.md`, `skills` and
  `agents`. Start bot sessions with `CLAUDE_CONFIG_DIR=~/.claude-work`.

Each skill's process is drawn as a flowchart in [docs/skills](docs/skills/README.md).

The diagram was generated with [Archify](https://github.com/tt-a1i/archify) from the repository
contents at commit `b98e2c2`.
