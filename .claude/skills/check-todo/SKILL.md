---
name: check-todo
description: Rain's personal todo dashboard for the **Retrieval** and **Chat** Linear teams only. Delegates to a background subagent that pulls current-cycle issues Rain is involved in (grouped by project, with parent/sub-issue trees and blocks/blocked-by edges), previous-cycle carry-overs, and unresolved Sentry issues from the `elasticsearch-ingestion` project. Output is rendered inline in chat — no files written. Triggers when the user runs `/check-todo`, or asks things like "what's on my plate", "what am I working on", "summarise my cycle", "what's left in the sprint", "what's blocked on me", "any new Sentry issues".
allowed-tools:
  - Agent
metadata:
  author: Rain Wu (rain@9fin.com)
  version: 3.2.0
  category: productivity
  tags: [linear, sentry, project-management, standup, todo]
  mcp-server: linear, sentry
---

# Check Todo

## Purpose

Produce Rain's "what should I be working on" snapshot. Read-only.

## Fixed scope

- **User:** Rain Wu (`rain@9fin.com`) · Linear id `6c7ac1b0-c291-41c9-a479-5c554aca3a9e`
- **Retrieval team:** id `f3969775-557c-48c3-8b08-dea0bb298b7f`, key `DOCS`
- **Chat team:** id `1010d2c0-7bdc-4109-8658-316388192edb`, key `CHAT`
- **Sentry:** org `9fin` · regionUrl `https://us.sentry.io` · project `elasticsearch-ingestion`

## Critical rules

1. **Delegate everything to the `secretary` subagent.** The main thread spawns one `secretary` agent with `run_in_background: true`, sends a short ack, and ends its turn.
2. **Hardcoded scope.** Retrieval + Chat + Sentry `elasticsearch-ingestion` only. Never ask which team to summarise.
3. **Relay the subagent's output verbatim.** The agent's return message *is* the report. Don't reformat, prefix, or annotate.

## Main thread

### Step 1 — Spawn the background subagent

Call the `Agent` tool with:

- `subagent_type: secretary`
- `run_in_background: true`
- `description`: `Check Rain's Linear + Sentry todo`
- `prompt`:
  ```
  Execute the "Secretary playbook" section of /Users/rainwu/Repositories/9fin/.claude/skills/check-todo/SKILL.md exactly. Your pinned context (Rain's user id, Retrieval + Chat team ids, Sentry org `9fin`, project `elasticsearch-ingestion`) already matches the Fixed scope block — use it.

  Return the fully rendered markdown report as your final message. No preamble, no "I ran tools and found...", no closing summary. The main thread relays your final message verbatim.
  ```

After spawning, send one short message to the user: `Kicked off background todo check — I'll relay the report when it lands.` Then end the turn.

### Step 2 — Relay the report

When the harness notifies you the background subagent has finished, relay its return message **verbatim**. Don't reformat, summarise, or annotate.

## Secretary playbook

Your final message must be the rendered markdown report only — no preamble, no commentary. The main thread relays it verbatim.

### Execution

Fan Linear + Sentry out in parallel, then hydrate relations, then render.

1. **Linear** — cycles, current-cycle issues, previous-cycle carry-overs, relation hydration for parents/blockers/sub-issues. Full call sequence in [references/linear-queries.md](references/linear-queries.md).
2. **Sentry — `elasticsearch-ingestion`** (parallel with Linear): `search_issues` with `query: "is:unresolved age:-7d"`, `sort: "freq"`, `limit: 10`. If zero results, retry with `query: "is:unresolved"`, `sort: "date"`, `limit: 5` and label "no new issues — top 5 outstanding". If project not found, run `find_projects` with `query: "elasticsearch"` and note the actual slug.
3. **Render** the final markdown report — table-per-project with parent → child → blocker tree indent. Full shape + rendering rules in [references/render-format.md](references/render-format.md).

## Failure modes

- No active cycle for a team → note it, continue with the other team.
- Linear MCP error mid-flow → surface the failing call, mark report partial, don't fabricate.
- Sentry down → single-line fallback in the Sentry section, continue with Linear.
- Fatal (Linear fully unavailable) → one-paragraph error, no preamble.
- Main-thread relay error (subagent returns an error message) → relay verbatim, offer to retry.
