---
name: overview
description: Analyze a selected sub-repo of the 9fin polyrepo workspace — lay out the source-code structure (excluding tests), resolve import dependencies between the top two levels of modules, group them by architectural layer, and write the result (architectural-style note + Mermaid `graph TD` + per-module summaries) to `claude-workspace/overview.md`. Triggers only when the user explicitly runs the `/overview` command.
allowed-tools:
  - AskUserQuestion
  - Task
  - Bash(ls:*)
  - Bash(tree:*)
  - Read
metadata:
 author: Rain Wu (rain@9fin.com)
 version: 3.0.0
 category: documentation
 tags: [visualization, knowledge-base]
---

# Overview

## Source, target, and output — read this first

- **Source (where this skill file lives):** `~/Repositories/9fin/claude-workspace/.claude/skills/overview/SKILL.md`. This is the *definition* of the skill. Do **not** analyze `claude-workspace/` itself.
- **Target (what gets analyzed):** the sub-repo the user selects in Step 1, e.g. `~/Repositories/9fin/chat-retrieval/`. All `tree`, `grep`, and `Read` operations during analysis run against the **target** path.
- **Output (where the result is written):** `~/Repositories/9fin/claude-workspace/overview.md`. The file is *always* written here, never inside the target repo. Each invocation overwrites the previous overview — by design, the workspace holds one overview at a time.
- The skill must work the same way regardless of which directory Claude was launched from. Never infer the target from `cwd`; always ask.

## Behavior

Two agents are involved, with a clean separation of concerns:

- **`arch-designer`** does the *analysis*: source-tree layout, import-graph resolution, layering classification, surfacing of cycles / boundary violations. It returns its findings as structured text in its completion message — **it does not write `overview.md`**.
- **`docs-writer`** does the *writing*: takes the arch-designer findings and composes the final `overview.md` (architectural-style note, Mermaid diagram, per-module summaries) in clean prose matching the repo's documentation conventions.

This split lets each agent play to its strength: arch-designer for structural reasoning, docs-writer for polished prose and style consistency.

The skill remains intentionally quiet — it only "pops up" twice:
1. **Pop-up #1** — `AskUserQuestion` at the start to choose the target repo.
2. **Pop-up #2** — a short summary after **both** background subagents finish.

Between those two points, the subagents run **in the background** sequentially (docs-writer cannot start until arch-designer's findings are available), and control returns to the user between phases.

## Instructions

Copy this checklist and check off items as you complete them:

```markdown
Task Progress:
- [ ] Step 1: Ask the User Which Repo to Analyze
- [ ] Step 2: Spawn arch-designer (analysis only) in the Background
- [ ] Step 3: On arch-designer Completion, Spawn docs-writer in the Background
- [ ] Step 4: On docs-writer Completion, Verify and Summarize
```

### Step 1: Ask the User Which Repo to Analyze (pop-up #1)

List candidate sub-repos:

```zsh
ls -1 ~/Repositories/9fin/ | grep -v -E '^(CLAUDE\.md|claude-workspace|.*-gitlab|\.DS_Store)$'
```

Use `AskUserQuestion` to present them as options. The user picks one. Store the selected name as `<repo>`.

If there are more than 4 candidates, group the less likely ones (e.g. Terraform-only repos like `aws-ssm-parameters`, `repos`) under one "Other" branch and ask a follow-up. Never include `claude-workspace` itself in the options.

Do **not** guess the repo. Always ask — even if the conversation seems to imply one — it makes the skill predictable.

### Step 2: Spawn arch-designer in the Background (analysis only)

Call `Task` with `subagent_type: arch-designer` **and `run_in_background: true`**. The prompt must be self-contained — the subagent has no view of this conversation. Include:

1. The **target** repo path (absolute): `/Users/rainwu/Repositories/9fin/<repo>`. Tell the subagent explicitly that all analysis runs against this path, *not* against `claude-workspace/`.
2. Instructions to:
   - Read `<target>/CLAUDE.md` and `<target>/README.md` first to ground its understanding of the repo's intended architecture.
   - Layout the source-code directory using `tree -L 3 -I '__pycache__|node_modules|.venv|dist|build|.git|tests|test'` (or `ls -R` as fallback) **rooted at the target repo**.
   - Identify the top two levels of source modules and resolve their import relationships (grep cross-module imports; Python: `from <module>` / `import <module>`; TS/JS: `import … from`).
   - Group modules by layer (domain / application / infrastructure / cross-cutting — or whatever style the repo actually uses).
   - Surface notable findings: import cycles, layering violations, unexpected couplings, dead code, orphaned modules.
3. **Output contract — read carefully:** arch-designer must NOT write `overview.md`. Instead, it returns its findings in its **completion message** as a structured block with the following sections (verbatim section headers, in this order):

   ```
   ## ARCHITECTURAL_STYLE
   <3–8 sentences: the style the repo actually exhibits, with concrete evidence. Note any divergence from what CLAUDE.md/README claim.>

   ## LAYERS
   <For each architectural layer, list its modules. Format: "- <layer>: <module>, <module>, …">

   ## MODULES
   <For each top-level (and notable second-level) source module:
   - **<module-path>** (layer: <layer>) — 1–4 sentence summary of responsibility, key types/entrypoints.>

   ## DEPENDENCY_EDGES
   <Raw list of import edges between top-two-level modules, one per line, in the form: "<from> -> <to>". Deduplicate. These will be rendered as the Mermaid graph.>

   ## FINDINGS
   <Bulleted list of 1–5 notable findings: cycles, boundary violations, dead code, unexpected couplings. Each one cites concrete file paths.>
   ```

   Keep the message itself self-contained and ASCII-clean — it will be passed verbatim to docs-writer as input.
4. A note that the subagent should not invoke `/overview` recursively — the brief above is the full job.

After the `Task` call returns (immediately, because it's backgrounded), **say one short sentence** to the user — e.g. `"arch-designer is analyzing <repo> in the background; docs-writer will compose overview.md after analysis completes."` — and stop. Do **not** poll, do **not** sleep, do **not** `ScheduleWakeup`. The runtime will notify you when the agent completes.

If the user starts new work in the meantime, handle that normally — the background notification will arrive whenever it arrives.

### Step 3: On arch-designer Completion — Spawn docs-writer

When the arch-designer notification fires, read its completion message and verify all five required sections are present (`ARCHITECTURAL_STYLE`, `LAYERS`, `MODULES`, `DEPENDENCY_EDGES`, `FINDINGS`). If any are missing or malformed, `SendMessage` back to the same arch-designer task asking for the specific gap (do **not** start a fresh agent), then wait.

Once the findings are complete, call `Task` with `subagent_type: docs-writer` **and `run_in_background: true`**. The prompt must include:

1. The **output path** (absolute): `/Users/rainwu/Repositories/9fin/claude-workspace/overview.md`. The agent must **overwrite** any existing file at that path. Do not write into the target repo.
2. The **target repo path** (absolute) so docs-writer can sample a few existing docs (e.g. `<target>/README.md`, `<target>/CLAUDE.md`) to match house style — heading depth, voice, bullet density, Mermaid conventions.
3. The **full arch-designer findings block** (paste verbatim — all five sections).
4. **Composition contract — the file MUST contain, in this order:**
   - A top-level `# Overview: <repo>` heading.
   - **§ Architectural style** — prose paragraph(s) based on `ARCHITECTURAL_STYLE`. Polish for readability; do not invent claims not present in the findings.
   - **§ Module dependency graph** — a single fenced ```mermaid block containing a `graph TD`. Build it from `DEPENDENCY_EDGES`, grouping nodes inside `subgraph` blocks per the `LAYERS` section. Use stable, readable node IDs (snake_case of the module path is fine). Do not introduce edges that aren't in the findings.
   - **§ Modules** — per-module summaries from `MODULES`, preserving the layer annotation. Light editorial polish allowed (clarity, flow); no new claims.
   - **§ Notable findings** — bulleted list from `FINDINGS`. Keep concrete file-path citations intact.
5. Style guardrails for docs-writer:
   - Do **not** add a Table of Contents, badges, install/run sections, or any boilerplate not in the contract.
   - Do **not** add emoji unless the target repo's existing docs use them.
   - Keep the whole file under ~250 lines; favor signal over completeness.
   - Add no commentary about its own role or the skill — the file is a standalone artifact for a future reader.
6. A note that docs-writer should **not** modify any file other than `/Users/rainwu/Repositories/9fin/claude-workspace/overview.md`.

After spawning docs-writer, **say one short sentence** to the user — e.g. `"arch-designer is done; docs-writer is now composing overview.md."` — and stop. Same rule as Step 2: no polling, no sleeping, no `ScheduleWakeup`.

### Step 4: On docs-writer Completion — Verify and Summarize (pop-up #2)

When the docs-writer notification fires:

1. `Read` `/Users/rainwu/Repositories/9fin/claude-workspace/overview.md` and confirm it contains all four required sections:
   - `# Overview: <repo>` heading
   - `## Architectural style`
   - `## Module dependency graph` with a fenced ```mermaid block containing `graph TD`
   - `## Modules`
   - `## Notable findings`
2. If any section is missing or the Mermaid block is malformed, `SendMessage` back to the **same** docs-writer task (do not start a fresh one) asking for the specific gap. Wait for that to complete, then verify again.
3. Once verification passes, post a short summary message to the user containing:
   - The target repo and the absolute path of the written file.
   - The architectural style identified (one phrase).
   - 1–3 notable findings (cycles, boundary violations, unexpected couplings, missing layers).
   - Nothing else — no diagram dump, no full file contents. The file is on disk for the user to open.

Keep the final summary under 6 lines. Terse is correct.

## Failure modes

- **arch-designer can't read the target repo:** abort the skill and tell the user — do not fabricate findings or hand empty findings to docs-writer.
- **docs-writer can't write the output file (permission prompt blocks the background sub-agent):** in `default` permission mode, every Write/Edit triggers an interactive prompt. A background sub-agent has no UI to answer it, so the call is effectively denied. The fix is `permissionMode: acceptEdits` in the docs-writer agent frontmatter (`claude-workspace/.claude/agents/docs-writer.md`) — it auto-accepts file edits and common filesystem commands for paths in the working directory or `additionalDirectories`. Project-level `settings.json` `permissions.allow` rules do **not** propagate to sub-agents. Note: agent files are loaded at session start; mid-session edits to frontmatter require a session restart to take effect.
- **Either agent times out or returns malformed output:** prefer `SendMessage` to the *same* task to recover, instead of restarting the chain — restarts re-run the analysis unnecessarily.
