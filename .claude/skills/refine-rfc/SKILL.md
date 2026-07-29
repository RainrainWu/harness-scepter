---
name: refine-rfc
description: Reads a Linear document (or a freeform prompt), plus the doc's own Linear comments, and drafts a refined or new RFC. Renders the full draft markdown in chat for review; posts to Linear only after explicit consent via `AskUserQuestion`. Two modes, inferred from `$ARGUMENTS`: a Linear doc URL/ID/slug triggers **refine mode** (fetch doc body + all comments → draft revised content that addresses the discussion); a freeform prompt with no URL triggers **write mode** (draft new content, ask which project/initiative to save under). Linear reads + writes only; no Slack/Notion fan-out. Triggers when the user runs `/refine-rfc`, or asks things like "revise the RFC", "refine this Linear doc based on the comments", "draft a new RFC about X", "write me an RFC for Y".
allowed-tools:
  - AskUserQuestion
  - Read
  - Write
  - mcp__linear__get_document
  - mcp__linear__list_documents
  - mcp__linear__list_comments
  - mcp__linear__list_projects
  - mcp__linear__list_initiatives
  - mcp__linear__save_document
metadata:
  author: Rain Wu (rain@9fin.com)
  version: 1.0.0
  category: docs
  tags: [linear, rfc, documents]
  mcp-server: linear
---

# Refine RFC

Read a Linear doc + its comments (or a freeform prompt), draft revised or new RFC content, chat-preview for review, post only on explicit consent.

## Critical rules
1. **Writes only after the Step 4 gate.** No auto-post. `mcp__linear__save_document` fires only on explicit `Post` selection.
2. **Doc scope only.** Skill reads the doc body + its own comments via `list_comments`. It does NOT sweep Slack, Notion, related issues, or project status updates — those are `secretary`'s job.
3. **Full body writes.** Linear's `save_document` takes the complete markdown body; skill assembles the full new content, not a patch.
4. **One doc per invocation.** No bulk.

## Steps

### 1 — Parse args → mode
Parse `$ARGUMENTS`:
- **URL / ID / slug** (matches `linear.app/…/document/<slug>` or a bare Linear document identifier) → **refine mode**. Any trailing prose after the URL is Rain's steering — hold it as extra guidance for Step 3.
- **Freeform prompt** (no URL) → **write mode**.
- **Empty** → `AskUserQuestion` (`header: "Mode"`) with `Refine an existing doc` / `Write a new doc` / `Cancel`. Refine → follow-up "Other"-only picker for the URL/ID.

### 2 — Fetch (refine mode) or Discover (write mode)

**Refine:** two parallel calls.
- `mcp__linear__get_document` — doc body + metadata (title, project, initiative).
- `mcp__linear__list_comments` (`documentId: <slug-or-id>`) — every comment. `quotedText` is present on inline (anchored) comments; nulls indicate top-level threads.

Render a one-paragraph summary before drafting: title, N comments, distinct authors, threaded vs one-off. **Zero comments** → say so and gate: `Proceed with prompt guidance only` / `Cancel`.

**Write:** ask save location.
- `mcp__linear__list_projects` (top 5 by recent activity — sort by `updatedAt` desc, filter to Retrieval team when unset).
- `AskUserQuestion` (`header: "Save to"`) with top 3 as quick picks + `Other` (accepts project name or initiative name; resolve via `list_projects` / `list_initiatives` if not an exact match).

### 3 — Draft
Compose the full new markdown body.

**Refine mode**: preserve the doc's existing structure and voice. Rewrite sections where comments concentrate; leave uncontentious sections alone. For each comment cluster:
- Accepted suggestion → new text incorporating it.
- Rejected / superseded suggestion → keep the original, add a brief inline `> Considered, not adopted — <reason>` only if the point is substantive.
- Inline (anchored) comments carry `quotedText` — pinpoint the exact sentence they anchor; don't refactor beyond that scope.
- Rain's `$ARGUMENTS` steering (any freeform text after the URL) takes priority over comment inference.

**Write mode**: assemble from Rain's prompt. Default skeleton:
```
## Context
## Problem
## Proposal
## Alternatives considered
## Open questions
```
Skip sections that don't apply. Match the tone/depth of the sibling RFCs already in the target project (fetch 1-2 recent ones via `list_documents` scoped to the project if unsure of the house style).

Render the full drafted markdown in chat under `### Draft — <title>`. Verbatim, so Rain reads it top to bottom.

### 4 — Gate
`AskUserQuestion` `multiSelect: false` (`header: "Draft"`) with four options:

- **`Post to Linear (Recommended)`** — `save_document`. Refine: same `id` + new `body`. Write: new doc with `title`, `body`, and `projectId` / `initiativeId` from Step 2. Confirm the Linear URL as it lands.
- **`Refine — give more guidance`** — end the turn with a one-line ack. Rain replies with extra guidance; the next turn re-runs Step 3 with the accumulated context (prompt + comments + prior draft + new guidance). No write.
- **`Save to scratchpad only`** — `Write` the markdown to `<scratchpad>/refine-rfc-<title-slug>-<timestamp>.md`. Print the path. No Linear write.
- **`Discard`** — no write, no scratchpad, end.

## Failure modes
- Doc URL/ID doesn't resolve → report verbatim; offer a picker from `list_documents` scoped to Rain's teams (`Other`-only overflow).
- `list_comments` empty in refine mode → surface, ask "proceed with prompt guidance only or cancel?" (per Step 2).
- `save_document` fails → report verbatim; the drafted markdown stays in chat for manual paste on Linear.
- Draft too large for chat comfortably → render it all anyway. Chat scrolls; truncation defeats the review-before-post purpose.
