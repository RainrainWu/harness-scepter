This repo is undergoing a large-scale refactor. The target architecture below
is the single source of truth.

## Refactor approach
- Work directly on main.
- Existing files are obsolete. Ignore them or delete them; do not migrate,
  preserve, or reference them.
- Create every file at its target location as described below.

## Target structure
```
harness-scepter/
├── .github/
│   ├── CODEOWNERS                 # The owner reviews every pull request
│   └── workflows/check.yml        # Runs scripts/check.py on every pull request and on main
├── CLAUDE.md                      # This file; applies only to sessions in this repo
├── README.md                      # Overview, architecture diagram, skill flowcharts
├── pyproject.toml, uv.lock        # The checker's dependencies and tool settings, locked for uv
├── docs/
│   ├── architecture-dark.svg      # Architecture diagram, dark theme
│   └── skills/                    # Skill flowcharts, for humans only (see its README.md)
│       └── <skill-name>/<mode>.json, <mode>.svg  # Archify source and its dark export
├── scripts/
│   ├── check.py                   # Entry point: checks the rules below that a tool can decide
│   ├── install.py                 # Entry point: links profile and skills into ~/.claude-work,
│   │                              # renders agents; run with uv from the repository root
│   ├── harness/                   # Clean Architecture's rings: entities (rules/ holds pure
│   │                              # functions), use_cases, adapters, entrypoints; imports point
│   │                              # inward and are absolute (harness.<layer>.<module>); every
│   │                              # model is a strict, frozen Pydantic model
│   └── tests/                     # pytest: rules on in-memory snapshots; adapters, command
│                                  # lines and the installer on temporary folders
├── profile/CLAUDE.md              # → ~/.claude-work/CLAUDE.md; rules for every session
├── skills/<skill-name>/
│   ├── SKILL.md                   # Goal, invariants, contract, process, heuristics, references
│   ├── references/                # <type>__<topic>.md: criteria, method, practice, communication
│   └── assets/                    # Output specs: <artifact>.schema.json
├── agents/<agent-name>/
│   ├── <agent-name>.md            # Responsibilities, invariants, heuristics,
│   │                              # memories, communication, references
│   ├── references/                # <type>__<topic>.md; no `name` field
│   └── assets/                    # Output specs: <mode>.schema.json
└── bots/
    ├── _shared/collaboration.md   # Shared bot rules, appended to every SOUL.md
    └── <bot-name>/                # SOUL.md, retro-log.md
```

## Layer responsibilities
- Bots own trigger conditions, event filtering, judgment, routing,
  bot-to-bot collaboration, and when to escalate to me. Work context
  (tech stack, project state) lives in bot memory. Each bot rebuilds its SOUL.md and
  _shared/collaboration.md from the local clone Umbrella syncs; this repo ships no sync scripts or
  git hooks.
- Skills are task contracts: inputs, steps, output format. Every skill sets
  `disable-model-invocation: true` and runs only when a bot sends a message
  starting with `/<skill-name>`.
- Sub-agents hold domain knowledge and their own rules of work only. They do not
  know who calls them or where their results go. Never mention any bot, skill,
  or other agent by name in sub-agent files.

## Rules
- Always use full names; never abbreviate. Agent `name` uses lowercase letters
  and hyphens only.
- This repo holds portable behavior only. Work content (how the company uses
  its tools, its specific products and environments, the overall system
  architecture, project state, people) never goes into this repo; it lives in
  the work profile's memory under ~/.claude-work/. Public tools and
  services (for example CloudWatch, Elasticsearch, Slack, Notion, Baseten) may
  be named.
- bots/<bot-name>/SOUL.md is the source of truth. Change a SOUL only in this
  repo; never edit a bot's local copy.
- Sub-agent memory, when used, is `memory: user` and lives under
  ~/.claude-work/agent-memory/, never in this repo.
- SOUL.md has five sections: Scope, Peer, Initiative, Delivery, Iteration.
  Keep it under 100 lines.
- An agent definition holds, in this order: `## Responsibilities` (the role, then one
  "- <Mode>: …" item per mode), `## Invariants` ("Never …, because …"), `## Heuristics`
  ("Prefer …, unless …", or "None of its own:" naming the reference), `## Memories` (where, the
  index, topic files, when to read and write, what never to store), `## Communication` (ending with
  returning the result in its mode's schema) and `## References` (each file with when to read it),
  at most 65 lines. Invariants and heuristics pass the same tests as a skill's. Everything else
  goes in references/, and each mode's output in assets/<mode>.schema.json, one per mode, linked
  from the definition as
  `{{CLAUDE_WORK_HOME}}/agents/<agent-name>/references/<file>.md` and
  `{{CLAUDE_WORK_HOME}}/agents/<agent-name>/assets/<mode>.schema.json`.
  Write every path under ~/.claude-work in a definition with `{{CLAUDE_WORK_HOME}}`, never a
  literal home folder: scripts/install.py renders it as this machine's expanded absolute path.
- Every agent sets `model: claude-opus-5-5` and `effort: high` as its default. Every skill sets
  `effort` in its frontmatter for its own steps, and every step that delegates to a sub-agent names
  its effort ("one task at max effort"), which overrides the agent's default. Choose by the cost of a
  wrong answer: max or xhigh for code, architecture and incident judgments, high for gathering and
  routine reports, medium for lookups. Continuing an instance keeps the effort it started with.
- SKILL.md holds, in this order: `## Goal` (at most 3 lines: the outcome, for whom, and which
  error is worse), `## Invariants` ("Never …, because …"), `## Contract` (paragraphs `Inputs`, an
  optional `Scope` for what is in or out, `Output` and `User gates`, covering every mode),
  `## Process` (only steps whose order matters; a sub-list per mode), `## Heuristics` (at most 5,
  "Prefer …, unless …"; the rest in references/, or "None of its own:" naming the reference that
  holds the judgment) and `## References`, at most 65 lines. Documentation goes in
  references/ and output specs in assets/. Link
  every file from SKILL.md with a path relative to the skill root and a note
  on when to read it, keeping links one level deep.
- What goes where in a skill:
  - An invariant is a rule whose breach harms someone outside the output: a leak, an act under the
    owner's name, a judgment about a person, an untraced claim. A `never` of that kind belongs in
    SKILL.md, not only in a reference; writing-style and decision-table rules stay in references.
    A "gate" that does not stop the run (draft instead of posting) is an invariant.
  - A heuristic is a judgment the skill itself makes, with an exception that is a real case, never
    one invented to fit the form; a rule without an exception is a contract or reference rule.
  - How a sub-agent does its part (its rules, its order of work) goes in the reference sent to it,
    not in the skill's step, and that reference stays whole even where it repeats an invariant.
  - At the line limit, cut detail a reference already holds and fold steps every mode shares,
    never the Goal or the invariants.
- A reference, a skill's or an agent's, is one type, named as its prefix before a double underscore
  (`criteria__signals-and-evidence.md`): criteria (a table to look up, judge or rank against, such
  as description, where to look, severity and exceptions), method (numbered steps; an agent's
  includes the check before returning), practice (grouped items on doing the work well, each with
  its reason) or communication (how the output's text reaches its reader: what each field or section
  says, tone, depth per audience and what stays out; never who receives it or where it goes, and
  never the structure its output spec holds). Only criteria uses tables, and only method numbers
  steps, so every procedure is found by its name. A skill's method spells out the steps inside its
  Process steps; SKILL.md keeps the overall order.
- Name a reference by its type and topic (`criteria__severity.md`, `communication__handoff.md`),
  never with a `-guide` or `-template` suffix. Fold a short file of the same type, read at the same
  moment as another, into it.
- An output format is a JSON Schema (draft 2020-12) at `assets/<artifact>.schema.json`, holding
  structure only: fields, order, allowed values, limits, and `x-render` where layout must be exact.
  Instructions about it go in SKILL.md, the agent definition or references/. An agent's result is
  `assets/<mode>.schema.json`, one per mode. A skill's main report is
  `assets/report.schema.json`; profile/CLAUDE.md says how a session fills and renders a spec.
- Maintaining this repo requires the Archify skill; docs/skills/README.md has the install command.
- Every skill has an Archify workflow diagram per mode, shown in a collapsible section of the root
  README and following docs/skills/README.md. Any change to a skill's process, inputs, user gates, delegated
  agents or outputs updates the diagram's JSON and regenerates its SVG in the same change; a new
  skill or mode adds one. Skills never link to their diagrams.
- Outside skills, reference other files by expanded absolute paths, never one that names a home
  folder: agent definitions use `{{CLAUDE_WORK_HOME}}`, and files installed unrendered (SOUL.md,
  collaboration.md) name the file instead, such as the work profile's CLAUDE.md.
- Run `uv run scripts/check.py --base main` from the repository root before opening a pull
  request, and fix every violation it prints. Set HARNESS_DENY_LIST to a file of company terms kept
  outside this repository, so it also scans for work content. Every rule a tool can decide is checked
  there; add a new check as a pure function in scripts/harness/entities/rules/ with a test in scripts/tests/,
  never as a separate script. The rules it cannot check still rest on this file.
- Code under scripts/ passes `uv run pytest`, `uv run ruff check`, `uv run ruff format --check` and
  `uv run ty check` (every function annotated; tests need no annotations), from the repository root,
  as CI does. Every bug fix there comes with a test that fails without it.
  Prefer a mainstream package to hand-written parsing; add it with `uv add`, so uv.lock pins it.
  Only adapters/ may import one, except Pydantic, which every layer's models use; the layer check
  enforces it.
- Compress, never amputate: to meet a line limit, shorten the wording and move detail into
  references or assets. Never drop a requirement, a literal path or command shape, a threshold, or
  a gotcha that fails silently; when that is still not enough, flag it.

## Roster
- Bots (created): Umbrella, Breeze, Shizuku
- Skills (created): tool-watch, tech-discovery, peer-pulse, wrap-up-cycle, meeting-prep,
  diagnose-anomaly, pr-review, refine-rfc, plan-issue, implement-issue, codebase-atlas,
  decision-brief, retro
- Sub-agents (created): secretary, code-maintainer, architect, anomaly-investigator, tech-scout

## Settled decisions
- Sub-agents keeps area knowledge in its own memory: one topic file per area,
  with MEMORY.md as the index.
- One sync, one commit: Umbrella fast-forwards the local clone, runs scripts/install.py and refreshes
  agent memory; then every bot rebuilds its SOUL from that clone and refreshes its own memory. A
  refresh rewrites memory into the current format and deletes what is no longer needed, keeping no
  old version. The steps live in bots/_shared/collaboration.md; no sync scripts or git hooks.
- CI runs the tests and scripts/check.py on every pull request and on main, as a required check. It
  sets no deny list, and no deny list counts as an empty one, so its work-content scan finds nothing;
  the real scan runs before a pull request is opened, with the deny list kept outside this repo.
- secretary keeps a map of the issue tracker and current initiatives in its own memory, never
  observations about individuals.
- peer-pulse keeps work-context notes about a person only in the caller's memory: work facts only,
  dated, never judgments about the person.
