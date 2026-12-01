# Skill flowcharts

One page per skill, with an [Archify](https://github.com/tt-a1i/archify) workflow diagram for each
mode. They are for people reading the repository: agents never read them, and skills never link to
them. Each diagram is an SVG that follows the reader's light or dark theme.

| Skill | Modes, one diagram each |
|---|---|
| [codebase-health](codebase-health.md) | — |
| [decision-brief](decision-brief.md) | refresh, event |
| [diagnose-anomaly](diagnose-anomaly.md) | — |
| [implement-issue](implement-issue.md) | — |
| [peer-pulse](peer-pulse.md) | — |
| [plan-issue](plan-issue.md) | — |
| [pr-review](pr-review.md) | — |
| [refine-rfc](refine-rfc.md) | draft, revise, review |
| [retro](retro.md) | — |
| [tech-discovery](tech-discovery.md) | papers, scan, evaluate |
| [tool-watch](tool-watch.md) | scan, trends, replace, size |
| [wrap-up-cycle](wrap-up-cycle.md) | — |

## Reading a diagram

Lanes, top to bottom:

| Lane | Node type | Holds |
|---|---|---|
| Caller | `external` | The invocation and what is returned to the caller |
| Skill | `backend` | Steps the skill runs itself, tagged with the reference or asset they follow |
| Sub-agents | `messagebus` | Each task sent to a sub-agent, with its mode |
| User gates | `security` | Every user gate, as an exception lane |
| Memory and files | `database` | Memory reads and writes, and files the skill keeps |

Edges: solid green is the main path, solid gray an ordinary step, dashed purple a branch, an
asynchronous write or a return, and dashed red leads into a user gate. Keep at most six columns (0 to 5) per diagram; split a mode
into its own diagram instead of crowding one.

## Updating a diagram

Archify must be installed to maintain this repository:

```
npx -y skills@latest add https://archify.si --skill archify --skill archify-pr --agent claude-code --global --copy --yes
```

1. Edit `docs/skills/<skill-name>/<mode>.json`, the diagram source. A new mode gets a new file and a
   section on the skill's page; a new skill gets a folder, a page and a row in the table above.
2. From the repository root, validate and render, then export the SVG:

   ```
   node ~/.claude/skills/archify/bin/archify.mjs finalize workflow docs/skills/<skill-name>/<mode>.json .archify/skills/<skill-name>-<mode>.html --quality showcase --json
   node ~/.claude/skills/archify/bin/export-svg.mjs .archify/skills/<skill-name>-<mode>.html docs/skills/<skill-name>/<mode>.svg auto
   ```

3. Commit the JSON and the SVG together. `.archify/` holds the intermediate HTML and is ignored.

`finalize` fails on layout problems, and a non-zero exit is never a pass. Fix the JSON and rerun
both commands. Without Archify, update the JSON anyway and say in the change that the SVG still
needs regenerating; a stale SVG fails silently.
