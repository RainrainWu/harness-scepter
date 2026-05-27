---
name: check-todo
description: Rain's personal todo dashboard for the **Retrieval** and **Chat** Linear teams only. Delegates to a background subagent that pulls current-cycle issues Rain is involved in (grouped by project, with parent/sub-issue trees and blocks/blocked-by edges), previous-cycle carry-overs, and unresolved Sentry issues from the `elasticsearch-ingestion` project. Output is rendered inline in chat — no files written. Triggers when the user runs `/check-todo`, or asks things like "what's on my plate", "what am I working on", "summarise my cycle", "what's left in the sprint", "what's blocked on me", "any new Sentry issues".
allowed-tools:
  - Agent
metadata:
  author: Rain Wu (rain@9fin.com)
  version: 3.0.0
  category: productivity
  tags: [linear, sentry, project-management, standup, todo]
  mcp-server: linear, sentry
---

# Check Todo

## Purpose

Produce Rain's "what should I be working on" snapshot. Read-only.

Scope is fixed: **Retrieval** (team id `f3969775-557c-48c3-8b08-dea0bb298b7f`, key `DOCS`) and **Chat** (team id `1010d2c0-7bdc-4109-8658-316388192edb`, key `CHAT`). Plus unresolved Sentry issues in the `elasticsearch-ingestion` project.

## Critical rules

1. **Delegate everything to a background subagent.** The main thread spawns one `general-purpose` subagent with `run_in_background: true`, sends a short ack, and ends its turn. The subagent does all the Linear + Sentry MCP calls and returns the rendered report as its final message.
2. **Hardcoded team scope.** Only Retrieval and Chat. Never ask which team to summarise — the subagent's prompt pins the IDs.
3. **Relay the subagent's output verbatim.** The agent's return message *is* the report. Don't reformat, prefix, or annotate.

## Instructions

### Step 1 (main thread): Spawn the background subagent

Call the `Agent` tool with:

- `subagent_type: general-purpose`
- `run_in_background: true`
- `description`: `Check Rain's Linear + Sentry todo`
- `prompt`:
  ```
  Read and execute the playbook at /Users/rainwu/Repositories/9fin/.claude/skills/check-todo/references/playbook.md exactly.

  Fixed context:
  - User: Rain Wu (rain@9fin.com), Linear user id 6c7ac1b0-c291-41c9-a479-5c554aca3a9e
  - Teams in scope (hardcoded — do NOT query list_teams, do NOT ask the user):
    - Retrieval (id: f3969775-557c-48c3-8b08-dea0bb298b7f, key: DOCS)
    - Chat (id: 1010d2c0-7bdc-4109-8658-316388192edb, key: CHAT)
  - Sentry org: 9fin (regionUrl: https://us.sentry.io)
  - Sentry project: elasticsearch-ingestion

  Today's date is provided via your environment.

  Return the fully rendered markdown report as your final message. Do NOT summarise it, do NOT add a preamble, do NOT mention that you ran tools — the main thread will relay your final message verbatim.
  ```

After spawning, send one short message to the user: `Kicked off background todo check — I'll relay the report when it lands.` Then end the turn.

### Step 2 (main thread, on subagent completion): Relay the report

When the harness notifies you the background subagent has finished, relay its return message **verbatim**. Don't reformat, summarise, or annotate.

## Failure modes

If the subagent returns an error (Linear MCP down, Sentry auth failure mid-flow, etc.), relay it verbatim and offer to retry. Don't fabricate a partial summary from main-thread context.
