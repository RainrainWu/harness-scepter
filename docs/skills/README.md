# Skill flowcharts

An [Archify](https://github.com/tt-a1i/archify) workflow diagram for each skill mode, shown in
collapsible sections under "Skills" in the root [README](../../README.md). They are for people
reading the repository: agents never read them, and skills never link to them. Every diagram is
exported in the dark theme.

## Reading a diagram

Lanes, top to bottom:

| Lane | Node type | Holds |
|---|---|---|
| Caller | `external` | The invocation and what is returned to the caller |
| Skill | `backend` | Steps the skill runs itself, tagged with the reference or asset they follow |
| Sub-agents | `messagebus` | Each task sent to a sub-agent, with its mode |
| User gates | `security` | Every user gate, as an exception lane |
| Memory and files | `database` | Memory reads and writes, and files the skill keeps |

The invocation node's tag shows the skill's own `effort`; each sub-agent node ends with the effort
that task runs at.

Edges: solid green is the main path, solid gray an ordinary step, dashed purple a branch, an
asynchronous write or a return, and dashed red leads into a user gate. Keep at most six columns (0 to 5) per diagram; split a mode
into its own diagram instead of crowding one.

## Updating a diagram

Archify must be installed to maintain this repository:

```
npx -y skills@latest add https://archify.si --skill archify --skill archify-pr --agent claude-code --global --copy --yes
```

1. Edit `docs/skills/<skill-name>/<mode>.json`, the diagram source. A new mode gets a new file and
   an image in its skill's section of the root README; a new skill gets a folder and a collapsible
   section under the bot that runs it.
2. From the repository root, validate and render, then export the SVG:

   ```
   node ~/.claude/skills/archify/bin/archify.mjs finalize workflow docs/skills/<skill-name>/<mode>.json .archify/skills/<skill-name>-<mode>.html --quality showcase --json
   rm -f docs/skills/<skill-name>/<mode>.svg
   node ~/.claude/skills/archify/bin/export-svg.mjs .archify/skills/<skill-name>-<mode>.html docs/skills/<skill-name>/<mode>.svg dark
   ```

   The exporter refuses to overwrite an existing file, so remove the old SVG first.

3. Commit the JSON and the SVG together. `.archify/` holds the intermediate HTML and is ignored.
4. Run `python3 scripts/check.py --base main`: it fails when a diagram names a file its skill does
   not have, and warns when a SKILL.md changed while none of its diagrams did.

`finalize` fails on layout problems, and a non-zero exit is never a pass. Fix the JSON and rerun
both commands. Without Archify, update the JSON anyway and say in the change that the SVG still
needs regenerating; a stale SVG fails silently.
