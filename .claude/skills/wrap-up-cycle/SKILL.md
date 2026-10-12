---
name: wrap-up-cycle
description: Rain's Friday ritual. Snapshot the current Retrieval cycle (issues by project with milestone headers, tree indent, blocker counts, previous-cycle carry-overs), then optionally draft + post Linear status updates for whichever projects Rain picks. ONE background secretary fetches everything (cycles, issues, milestones, hydration) and pre-computes activity buckets — capped at 3 bullets per section (Blockers / This week / Next week), higher-priority first, related issues folded together. Each posted update opens with a `> This update was summarized by Rain's Claude Agent at <ISO timestamp>` heading. Gates: draft picker → confirm-post → (only if posting) health form → write. Verify runs unconditionally after any successful post — no user prompt. Retrieval team only. Triggers when the user runs `/wrap-up-cycle`, or asks things like "what's on my plate", "check my cycle", "summarize my week", "what did I do this week", "any updates to post", "post my weekly updates", or "verify my posted updates".
allowed-tools:
  - AskUserQuestion
  - Agent
  - Read
  - mcp__linear__save_status_update
  - mcp__linear__get_status_updates
  - Bash(bash /Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/wrap-up-cycle/scripts/quarter-window.sh:*)
  - Bash(bash /Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/wrap-up-cycle/scripts/london-timestamp.sh:*)
metadata:
  author: Rain Wu (rain@9fin.com)
  version: 3.1.0
  category: personal-workflow
  tags: [linear, cycle, weekly-update, project-status, milestones, retrieval, friday]
  mcp-server: linear
---

# Wrap Up Cycle

Snapshot the current Retrieval cycle, then optionally draft + post Linear status updates for whichever projects Rain picks; anything posted is then verified unconditionally. Retrieval-only.

## Fixed scope

- **User:** Rain Wu (`rain@9fin.com`) · Linear id `6c7ac1b0-c291-41c9-a479-5c554aca3a9e`
- **Retrieval team:** id `f3969775-557c-48c3-8b08-dea0bb298b7f`, key `DOCS`

## Critical rules

1. **All snapshot reads via one background secretary.** Main thread only writes (Step 3c) + verifies read-only (Step 4).
2. **Every write gate needs consent.** draft picker → confirm-post → health → write. Verify runs unconditionally after any successful post — no gate.
3. **Never edit or delete existing updates.** `save_status_update` is the only write.
4. **Buckets share the snapshot issue set** — trade-offs in [pulse-format.md § Buckets + aggregation](references/pulse-format.md#buckets--aggregation).

## Reference files

- [read-linear.md](references/read-linear.md) — MCP call catalog + secretary return contract.
- [pulse-format.md](references/pulse-format.md) — canonical Linear-update format (buckets, aggregation, structural rules).
- [render-format.md](references/render-format.md) — snapshot + activity block templates, emoji glyphs, tally line.
- [verify.md](references/verify.md) — Step 4 read call, benchmarks, report format, failure modes.

## Main thread

### Step 1 — Spawn the secretary

`Agent { subagent_type: secretary, run_in_background: true, description: "Wrap-up-cycle: fetch Retrieval snapshot + activity", prompt: "Execute Step 1 — Fetch of /Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/wrap-up-cycle/references/read-linear.md, aggregate per pulse-format.md#buckets--aggregation, render each draftBody per pulse-format.md#canonical-body-shape and snapshot/activity blocks per render-format.md. Return the JSON blob defined in read-linear.md § Return contract — no fences, no preamble." }`.

Ack: `Kicked off background cycle scan — I'll relay the snapshot when it lands.` End turn.

### Step 2 — Snapshot + draft picker

On notification, parse JSON. Fatal `"error"` → surface verbatim; stop. Otherwise relay `snapshotReport` verbatim (with `_No issues in current cycle._` when empty).

Gate: `AskUserQuestion { header: "Draft?", multiSelect: true }` — `<n>. <shortName>` per project (max 4 quick picks, `Other` for overflow), always append `"Nothing to post"`; add `"Don't summarize anything"` when only ONE project is offered. Zero picks / `"Nothing to post"` → `No updates posted.` End turn.

### Step 3a — Confirm-post

Print each picked project's `activityBlock` (blank line between, picker order). Drop entries where `draftBody: null`.

Gate: `AskUserQuestion { header: "Post", multiSelect: true }` — `<n>. <shortName>` per drafted project; add `"Don't post"` when only one. Zero picks / `"Don't post"` → `No updates posted.` End turn; skip Steps 3b + 4.

### Step 3b — Health

One `AskUserQuestion` call, one question per to-post project, `header: "Health"`, single-select — `Health for <shortName>?` → **On track** / **At risk** / **Off track** = `onTrack` / `atRisk` / `offTrack`. Cap 4 questions per call; chunk if more.

### Step 3c — Write + tally

Capture ONE fresh London timestamp for this batch, substitute the `{{ISO timestamp}}` placeholder in each approved project's `draftBody` (spec: [read-linear.md § Step 3](references/read-linear.md#step-3--write-main-thread)), then call `mcp__linear__save_status_update` with the finalized body. Reuse the same timestamp across every write this turn. Capture each returned `id` + `createdAt` for Step 4. Individual write error → surface, skip project, continue. Always emit the tally per [render-format.md § Tally line](references/render-format.md#tally-line-step-3c).

### Step 4 — Verify posted updates (always)

Runs unconditionally whenever Step 3c posted at least one update — **no gate, no user prompt**. Execute [verify.md](references/verify.md) against each posted project, print its report block, end turn. Read-only — never re-post or auto-fix. Skip Step 4 only when Step 3c posted zero updates (every write errored, or the user picked "Don't post" at Step 3a).

## Failure modes

Format-side in [pulse-format.md](references/pulse-format.md#format-side-failure-modes); verify-side in [verify.md](references/verify.md#failure-modes). Flow-level cheat sheet (details inline in each step):

| Situation | Action |
|---|---|
| Secretary JSON has `"error"` | Surface verbatim; stop; no picker |
| `save_status_update` errors on one project | Surface; skip project; continue; still run Step 4 for successful posts |
| Zero posts landed in Step 3c | Emit tally; do NOT run Step 4 |
