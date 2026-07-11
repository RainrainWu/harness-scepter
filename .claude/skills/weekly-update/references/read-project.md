# Read project (Step 3 subagent brief)

Each subagent prompt supplies `projectId`, `projectName`, `WINDOW_START`, `TODAY`, and Rain's Linear user id (from `mcp__linear__get_user`, cached after first call). The subagent returns three buckets in one JSON blob:

1. **`progress`** — issues where Rain is `assignee` OR `creator` with `updatedAt >= WINDOW_START` that had a **meaningful change in the window** (state moved, closed, or Rain commented on it via `mcp__linear__list_comments`). One verb-led intent bullet per issue.
2. **`blockers`** — same Rain-scoped issue set, no time filter, issues currently in a `Blocked` state OR with unresolved `blockedByRelations`. Capture `id`, `title`, and one short `reason` (`blocked by <TICKET-ID> <title>` or `state=Blocked`).
3. **`plan`** — Rain-scoped issues that are **currently open** (`state.type in (unstarted, started, backlog)`), no time filter, ranked by: (a) in current cycle first, (b) priority (1=Urgent → 4=Low), (c) most-recently-updated. Cap at 6 items per project. For each capture `id`, `title`, `state`, `priority`, `cycle`, and one verb-led intent bullet describing what Rain intends to advance next.

Return a compact JSON blob only — no prose:

```json
{ "progress": [ { "id": "…", "title": "…", "state": "…", "updatedAt": "…", "summary": "one-line intent bullet" } ],
  "blockers": [ { "id": "…", "title": "…", "reason": "…" } ],
  "plan":     [ { "id": "…", "title": "…", "state": "…", "priority": 3, "cycle": "…", "summary": "one-line intent bullet" } ] }
```

Every `summary` bullet is verb-led, one line, intent-only — no class/function/variable names.
