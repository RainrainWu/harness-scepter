# harness-check rules

Which CLAUDE.md rules the script checks, and how to check the rest on a change. Read this before
reviewing the changed files. CLAUDE.md is the source of truth; when this list and CLAUDE.md
disagree, report the mismatch.

## Checked by assets/check.py

- Line limits: SKILL.md and agent definition bodies at most 65 lines; SOUL.md under 100 lines.
- SOUL sections: Scope, Peer, Initiative, Delivery, Iteration, in that order.
- Frontmatter: every skill's name, `disable-model-invocation: true` and `effort`; every agent's
  name, `model` and default `effort`.
- Links: every reference and asset is linked from its SKILL.md and every link resolves; every agent
  reference is linked from its definition by its expanded absolute path.
- Names: references by topic without a `-guide` or `-template` suffix; Markdown assets
  `<artifact>-template.md`.
- Isolation: sub-agent files never name a bot, a skill or another agent.

## Judgment checks on a change

For each changed file, check:
- Work content: no company or product names beyond public tools, internal hostnames or URLs, company
  repository or environment names, people, or project state.
- Compress, never amputate: when a change shortens or moves text, every requirement, literal path,
  command shape, threshold and silently failing gotcha from before is still somewhere, in the file
  or in a reference or asset it links.
- Diagrams: a change to a skill's process, inputs, user gates, delegated agents or outputs changes
  its `docs/skills/<skill>/<mode>.json` and `.svg` in the same change; a new skill or mode adds
  one, and the root README's Skills section shows it.
- Effort: every step that delegates to a sub-agent names its effort, chosen by the cost of a wrong
  answer.
- Links outside skills use expanded absolute paths; skills never link to their diagrams.
- Full names, never abbreviations.
- Settled decisions and layer responsibilities in CLAUDE.md still hold, for example no sync scripts
  or git hooks, and sub-agents never knowing their caller.
