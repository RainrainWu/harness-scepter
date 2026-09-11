---
name: refine-rfc
description: Write and revise 9fin technical design docs (RFCs) on Linear, routing on whether the doc exists yet. **No RFC doc** → **rfc-initiation**: draft from an AI Hub (AIH) issue filed with the "Agentic RFC Template" — its form answers are the spec — then create the document, parented to that issue. **RFC doc exists** → **rfc-refinement**: read every review comment for context but act on every unresolved thread Rain authored, redraft those points and reply once per thread. Both paths run the same two stages: the `arch-designer` subagent resolves every reference and verifies claims against the code, then the `rfc-editor` subagent drafts under the checked section headings and writes only past an explicit gate. Also accepts a doc URL, or a freeform prompt when there is no template issue. Triggers when the user runs `/refine-rfc`, or asks things like "write the RFC for AIH-123", "start an RFC from this ticket", "address the RFC comments", "revise the RFC", "draft a new RFC about X".
allowed-tools:
  - AskUserQuestion
  - Agent
  - SendMessage
  - Read
  - Write
  - Bash(bash /Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/refine-rfc/scripts/london-timestamp.sh:*)
metadata:
  author: Rain Wu (rain@9fin.com)
  version: 6.1.0
  category: docs
  tags: [linear, rfc, documents, aih, design-review]
  mcp-server: linear
  template: Agentic RFC Template (AIH, id 4d744b76-cfff-4fd1-a370-c86fe65e2db1)
  template-reconciled: 2026-09-09T15:54:09Z
---

# Initiate or Refine RFC

Orchestrator: pick the input → `arch-designer` builds the context brief → route on whether the RFC document exists → delegate to **rfc-initiation** or **rfc-refinement** → that path drafts via `rfc-editor` and writes only past the gate.

**The loop:** a document is written, parented to the issue → Rain reviews it → he comments wherever he wants a change → he runs the skill again → refinement addresses **every unresolved thread he authored** and replies once each. He clears the threads; repeat until he has no unanswered comment.

## Rules
1. **Orchestrate only.** No `mcp__linear__*` tool here by design: reads belong to `arch-designer`, writes to `rfc-editor`. If an `Agent` call errors, say so and stop — no inline fallback.
2. **The template issue is the spec.** Checked `Required Sections` are the section list, in template order; add none, drop none. Written as H1s they drop any trailing parenthetical (`Scope (Assumptions)` → `Scope`), per [`rfc-layout.md`](references/rfc-layout.md). `Prompts` is the ask, in Rain's words.
3. **Writes only past the gate.** `rfc-editor` is always spawned draft-only; every write happens on a follow-up `SendMessage` to that same instance.
4. **Context flows as a file path**, never a retelling — the editor must see what the architect saw.
5. **Never `@`-mention or assign anyone.** Linear notifies on mention. RACI people cells ship empty for Rain — not `TBD`.
6. **One doc per invocation.** No bulk.
7. **Unsettled is a first-class answer.** Ask Rain where the context is genuinely unclear, always with a recommendation and its reason — never a bare "you decide". `Leave open` is always offered and is never a failure: it ships one `> ⚠️ **Open question** — …` line and never blocks the draft.
8. Shape, headline and timestamp: [`rfc-layout.md`](references/rfc-layout.md); diagram palette: [`diagram-palette.md`](references/diagram-palette.md). Section content and length: [`rfc-sections.md`](references/rfc-sections.md). Scripts, keychain and GraphQL: [`linear-api.md`](references/linear-api.md) — never hand-roll a query or a `curl`.

## Steps
### 1 — Pick the input
Parse `$ARGUMENTS`; trailing prose is Rain's steering, carried verbatim into both stages.

| input | path |
|---|---|
| `AIH-123` or an issue URL | initiation, pending the route signal |
| a document URL / ID / slug | refinement |
| freeform prompt | initiation, no template issue |
| empty | `AskUserQuestion` (`header: "Input"`): `RFC ticket (AIH-…)` / `Refine an existing doc` / `Write from a prompt` / `Cancel`; the first two take an `Other`-only follow-up |

### 2 — Context brief
Read and follow [`architect-brief.md`](references/architect-brief.md). It returns a brief path, opens with the route signal, and carries the `## Clarifications` block Step 2.5 acts on.

### 2.5 — Clarify what's unclear
The brief's `## Clarifications` block is the work list — at most 4, each carrying a recommendation and its reason. One `AskUserQuestion` for all of them at once, `multiSelect: false`, each question's `header` and wording verbatim from the brief. Options per question: the `recommended:` line **first**, marked `(Recommended)`; then each `alternative:`; then `Leave open`, which ships that entry's `if left open:` line. `Other` covers a steer none of them anticipated.

Then **append** the outcome to the brief file under `## Clarifications — answered` — one line per question naming the question, the option chosen, and `left open` where that was the pick — so the brief stays the only carrier of context (rule 4). An empty block, or `none` under the heading, skips the call; never invent a question to fill it.

### 3 — Delegate
- `existing doc: none` → [`rfc-initiation.md`](references/rfc-initiation.md)
- `existing doc: <url>`, or a document URL was the input → [`rfc-refinement.md`](references/rfc-refinement.md)

The route signal overrides Step 1's provisional pick: a template issue that already has a document **refines it**, never creating a second. Both paths end by executing [`verify.md`](references/verify.md) — unconditional whenever anything was written to Linear, boolean-only, read-only but for the repairs it names.

## The gate
Both paths end at the same `AskUserQuestion`, `multiSelect: false` (`header: "Draft"`), after rendering the draft in chat verbatim under `### Draft — <title>` at full length, since truncation defeats the review the gate exists for. State what `Post` will write before asking.

| option | effect |
|---|---|
| `Post to Linear (Recommended)` | `SendMessage` the *same* `rfc-editor` instance to write, so it posts the draft Rain just read, not a redraft. Each path defines that write |
| `Refine — give more guidance` | One-line ack, end the turn. Rain's next message returns to the same instance with brief + prior draft + new guidance. No write |
| `Save to scratchpad only` | `Write` the markdown to `<scratchpad>/<path-name>-<identifier>-<timestamp>.md`, print the path. No Linear write |
| `Discard` | Nothing written anywhere. End |

## Failure modes
| Situation | Action |
|---|---|
| `Agent` unavailable, or either subagent errors | Report verbatim and stop; never read Linear or draft here |
| Identifier doesn't resolve | The architect reports it verbatim; offer a picker from its sweep (`Other`-only overflow) |
| Brief arrives with no route signal | Ask the architect via `SendMessage`; assume `none` only for a document-URL input |
| Both an issue and a document URL given | Refine the document; say the issue was read as context only |
| Draft too large for chat | Render it all anyway |
| `Leave open` picked on every clarification | Draft proceeds, each as one open-question line. Never block, never re-ask |
| A clarification arrives with no recommendation | `SendMessage` the architect for one; "you decide" is not an option set |
| More than 4 unclear areas | Ask the 4 with the largest effect; the rest ship as `Open questions` |
