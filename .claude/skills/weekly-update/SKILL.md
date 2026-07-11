---
name: weekly-update
description: Summarize Rain's last-7-days Linear activity on Retrieval-team projects whose target date lands in the current quarter, then optionally post one or more of the drafts as project status updates. Each project block has three sections — Blockers, This week (retrospective), Plan for next week (prospective) — so the same output doubles as a personal to-do dashboard. Presents a picker (multi-select) of matching projects, gathers Rain's assigned/authored issue activity + blocker signals + upcoming open issues per selected project, then a combined form chooses which drafts to post and picks each health. Only writes via `save_status_update`, only through explicit gates. Triggers when the user runs `/weekly-update`, or asks things like "summarize my week", "give me a weekly update", "post project status updates", "write updates for my Retrieval projects", "what happened on my projects this week", or "what's my plan for next week".
allowed-tools:
  - AskUserQuestion
  - Agent
  - Read
  - mcp__linear__list_teams
  - mcp__linear__list_projects
  - mcp__linear__get_project
  - mcp__linear__list_issues
  - mcp__linear__get_issue
  - mcp__linear__list_comments
  - mcp__linear__get_status_updates
  - mcp__linear__save_status_update
  - mcp__linear__get_user
  - Bash(bash /Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/weekly-update/scripts/quarter-window.sh:*)
metadata:
  author: Rain Wu (rain@9fin.com)
  version: 1.0.0
  category: personal-workflow
  tags: [linear, weekly-update, project-status, retrieval, bullets]
  mcp-server: linear
---

# Weekly Update

Summarize Rain's last-7-days activity on **Retrieval-team** projects targeting the **current quarter**, then optionally post the drafts as Linear project status updates. Bullets only — no paragraphs anywhere.

## Rules

1. **Team scope: Retrieval only.** Never surface projects from other teams.
2. **Membership scope: Rain only.** Filter `list_projects` with `member: "me"` (lead OR member).
3. **Quarter filter.** Keep projects whose `targetDate` falls within `[QUARTER_START, QUARTER_END]`. No-target-date projects are excluded and footnoted so nothing goes silently missing.
4. **Activity scope: Rain only.** Progress = issues where Rain is `assignee` OR `creator` with `updatedAt >= WINDOW_START`. Plan = same Rain-scoped set restricted to **currently open** (`state.type in (unstarted, started, backlog)`), no time filter.
5. **Three-section output per project.** Every block MUST render, in order: `🚧 Blockers` (omit heading if empty), `**This week**`, `**Next week**`. All three come from Linear reads — never invent plan items.
6. **Bullets only.** Every summary/plan line and every posted body is a verb-led one-line bullet at **intent altitude** — no class/function/variable names, no implementation detail.
7. **Exactly two gates.** (a) multi-select which projects to summarize, (b) one combined form that picks which drafts to post AND picks each of their healths.
8. **Read-first, one write op.** `save_status_update` is the only write. Never edit or delete existing updates.
9. **No inline `$VAR` / `$(...)` in Bash calls.** Date math runs via the bundled script; downstream tool calls use literal values parsed from its output.

## Steps

### 1 — Compute window + current quarter

```bash
bash /Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/weekly-update/scripts/quarter-window.sh
```

Parse `WINDOW_START`, `QUARTER_START`, `QUARTER_END`, `QUARTER_LABEL` from stdout. Announce the window + quarter label to the user in one line (e.g. `Window: 2026-07-04 → 2026-07-11 · Quarter: Q3 2026`). Use the literal parsed values in every downstream call.

### 2 — Fetch Retrieval projects, present picker

1. `mcp__linear__list_teams` → capture id where `name == "Retrieval"`.
2. `mcp__linear__list_projects` for that team with `member: "me"`. If the MCP call doesn't accept a team filter, pull broader (still with `member: "me"`) and drop non-Retrieval client-side.
3. Client-side filter: `targetDate != null AND QUARTER_START <= targetDate <= QUARTER_END AND status.type NOT IN (completed, canceled)`. Collect the excluded no-target-date active projects for the footer.
4. For each survivor, fetch its most recent status update via `mcp__linear__get_status_updates` (limit 1) to populate `Health` and `Last Update`.
5. Render a markdown table sorted by target date ascending, then most-recently-updated: columns `# | Project | Target Date | Health | Last Update` (health cell: `onTrack / atRisk / offTrack / —`). Footer `_Excluded (no target date): <name1>, <name2>_` only when non-empty.
6. `AskUserQuestion` (`header: "Projects"`, `multiSelect: true`) — up to 4 quick-pick labels of the form `<n>. <short-name>` (truncate names to ~40 chars), overflow via `Other`. If the user picks nothing, stop cleanly.

### 3 — Gather progress + blockers + plan per selected project

Spawn one **`secretary`** subagent per selected project **in parallel** (single message, multiple `Agent` tool calls; foreground). Each returns three buckets (`progress`, `blockers`, `plan`) in a single JSON blob — see [references/read-project.md](references/read-project.md) for inputs, bucket definitions, ranking, and JSON shape. Fan the calls out concurrently, then collate.

### 4 — Present summaries, pick which to post, post

Render each selected project, run the combined post + health form, then write updates for the chosen projects. Full rendering template, gate structure, and posting logic in [references/pulse-format.md](references/pulse-format.md).

## Failure modes

| Situation | Action |
|---|---|
| Retrieval team not found in `list_teams` | Report; ask user to check MCP auth; stop |
| Zero projects match quarter filter | Show the excluded-no-target-date footer if any; stop |
| Secretary subagent returns empty for a project | Render `_No qualifying activity in the window._`; still eligible to post |
| Secretary subagent errors | Surface verbatim; drop that project from the post picker |
| `save_status_update` errors | Surface verbatim; skip that project; continue posting the rest |
| User picks zero projects in either picker | Stop cleanly with no writes |
