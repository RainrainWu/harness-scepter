---
name: overview
description: Analyze a selected sub-repo of the 9fin polyrepo workspace — lay out the source-code structure (excluding tests), resolve import dependencies between the top two levels of modules, group them by architectural layer, and write the result (architectural-style note + Mermaid `graph TD` + per-module summaries) to `claude-workspace/overview.md`. Triggers only when the user explicitly runs the `/overview` command.
allowed-tools:
  - AskUserQuestion
  - Bash(ls:*)
  - Bash(tree:*)
  - Read
  - Task
metadata:
 author: Rain Wu (rain@9fin.com)
 version: 3.0.0
 category: documentation
 tags: [visualization, knowledge-base]
---

# Overview

## Source, target, output

- **Source (this skill):** `claude-workspace/.claude/skills/overview/SKILL.md` — do NOT analyze `claude-workspace/` itself.
- **Target (analyzed):** the sub-repo the user selects. All `tree`/`Read`/`grep` operations run against this path.
- **Output:** `/Users/rainwu/Repositories/9fin/claude-workspace/overview.md` — always here, overwrites previous, never inside the target repo.

## Behavior

`arch-designer` does the analysis (source tree, import graph, layering, cycles) and returns findings as structured text in its completion message — it does **not** write the file. `docs-writer` takes those findings and composes `overview.md`. Both run in the background sequentially; the skill surfaces to the user only twice: the repo picker (Step 1) and the final summary (Step 4).

## Instructions

### Step 1 — Ask which repo

Run `ls -1 ~/Repositories/9fin/ | grep -v -E '^(CLAUDE\.md|claude-workspace|.*-gitlab|\.DS_Store)$'` and present results via `AskUserQuestion`. Never include `claude-workspace`. If >4 candidates, group unlikely ones (e.g. Terraform-only repos) under "Other". Store selection as `<repo>`.

### Step 2 — Spawn arch-designer (background)

Prompt must include: target path `/Users/rainwu/Repositories/9fin/<repo>` (all analysis here, not claude-workspace); read `CLAUDE.md` + `README.md` first; layout via `tree -L 3 -I '__pycache__|node_modules|.venv|dist|build|.git|tests|test'`; resolve top-two-level import edges; group by layer; surface cycles/violations.

**Output contract — arch-designer must return exactly these five sections:**
```
## ARCHITECTURAL_STYLE
<3–8 sentences: style the repo actually exhibits, with evidence.>

## LAYERS
<- <layer>: <module>, <module>, …>

## MODULES
<- **<module-path>** (layer: <layer>) — 1–4 sentence summary.>

## DEPENDENCY_EDGES
<<from> -> <to>  (one per line, deduplicated)>

## FINDINGS
<1–5 bullets: cycles, violations, dead code. Cite concrete file paths.>
```

After spawning, tell the user in one sentence that analysis is running, then stop. No polling, no sleeping.

### Step 3 — On arch-designer completion, spawn docs-writer (background)

Verify all five sections are present. If any are missing, `SendMessage` to the same task — don't restart.

Prompt docs-writer with: output path `/Users/rainwu/Repositories/9fin/claude-workspace/overview.md` (overwrite); target repo path (to sample existing docs for house style); the full arch-designer findings verbatim.

**Composition contract — `overview.md` must contain in this order:**
1. `# Overview: <repo>` heading
2. **§ Architectural style** — prose from `ARCHITECTURAL_STYLE`; no invented claims
3. **§ Module dependency graph** — single `graph TD` Mermaid block built from `DEPENDENCY_EDGES`, nodes grouped in `subgraph` blocks per `LAYERS`
4. **§ Modules** — per-module summaries from `MODULES` with layer annotation
5. **§ Notable findings** — bullets from `FINDINGS` with file-path citations intact

No ToC, no badges, no install/run sections, no emoji unless the target repo uses them. File under ~250 lines. No other files modified.

After spawning, tell the user docs-writer is composing the file, then stop.

### Step 4 — On docs-writer completion, verify and summarize

`Read` the output file and confirm all five sections and a valid `graph TD` Mermaid block are present. If anything is missing, `SendMessage` to the same docs-writer task. Once verified, post a ≤6-line summary: target repo, output path, architectural style (one phrase), 1–3 notable findings. No diagram dump.

## Failure modes

- **arch-designer can't read the target repo:** abort and tell the user — don't pass empty findings to docs-writer.
- **docs-writer write blocked:** requires `permissionMode: acceptEdits` in `docs-writer.md` frontmatter (session restart needed after edit). Project-level `settings.json` permissions don't propagate to subagents.
- **Agent times out or returns malformed output:** `SendMessage` to the same task to recover; don't restart the chain.
