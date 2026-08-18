# Linear MCP call catalog

Every Linear touch in `/wrap-up-cycle`. ONE background secretary spawn does all reads (Step 1); the main thread does the one write (Step 3). Aggregation lives in [pulse-format.md](pulse-format.md); rendering in [render-format.md](render-format.md).

## Step 1 — Fetch (secretary)

Scoped to the Retrieval team (id `f3969775-557c-48c3-8b08-dea0bb298b7f`). Compute the 7-day activity window first (avoids shell substitution safety checks):

```bash
bash /Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/wrap-up-cycle/scripts/quarter-window.sh
```

Parse literal `WINDOW_START` and `TODAY` from stdout. Then, in parallel where possible:

1. `mcp__linear__list_cycles` — `team: <retrieval-id>`. Capture the current + previous cycle: `id`, `title`, `startsAt`, `endsAt`.
2. `mcp__linear__list_issues` — `team: <retrieval-id>`, `cycle: <currentId>`, `assignee: "me"`, `limit: 100`. Drop `completed`/`canceled` unless completed in the last 24h or a parent/blocker of in-flight work. **This same set feeds the snapshot AND the activity buckets — no second issue query.**
3. `mcp__linear__list_issues` — `team: <retrieval-id>`, `cycle: <previousId>`, `assignee: "me"`, `limit: 100`. Keep only `state.type IN (backlog, unstarted, started)` — carry-overs.
4. For each distinct project appearing in the current-cycle set: `mcp__linear__list_milestones` — `project: <projectId>`. Sort by `targetDate` ascending. Pick as the project's `current` milestone: the earliest with `targetDate >= TODAY`; fall back to the earliest ordered milestone if all are past; `null` if the project has none. Keep `name` + `targetDate`.
5. Hydrate relations (batch, avoid N+1):
   - **Parent tree rows** — for open current-cycle issues with `parentId`, `mcp__linear__get_issue` on the PARENT for title + state.
   - **Blocker count marker** — for issues whose state name contains "Blocked" OR that carry `blockedByRelations`, `mcp__linear__get_issue` on the ISSUE ITSELF with `includeRelations: true` for the count. Do NOT hydrate external blocker tickets — they never render as rows.
6. `mcp__linear__get_user "me"` — verify Rain's id if not already `6c7ac1b0-c291-41c9-a479-5c554aca3a9e`.

## Return contract (secretary → main thread)

After finishing all Step 1 reads + aggregation ([pulse-format.md § Buckets + aggregation](pulse-format.md#buckets--aggregation)) + rendering ([pulse-format.md § Canonical body shape](pulse-format.md#canonical-body-shape) for `draftBody`, [render-format.md](render-format.md) for `snapshotReport` + `activityBlock`), the secretary returns a single JSON blob (no markdown fences, no preamble):

```json
{
  "snapshotReport": "<full rendered snapshot markdown>",
  "projects": [
    {
      "projectId", "projectName", "shortName",
      "milestone": {"name", "targetDate"} | null,
      "activityBlock": "<per-project activity markdown, with ## header>",
      "draftBody": "<canonical Linear-update body per pulse-format.md — no ## header>",
      "hasProgress": true
    }
  ]
}
```

Per-project errors → still emit an entry with `activityBlock: "_<error>_"`, `draftBody: null`, `hasProgress: false`. Fatal → `{"error": "..."}`.

## Step 3 — Write (main thread)

Capture ONE fresh `Europe/London` ISO 8601 timestamp for this write batch — reuse the same value across every project posted this turn:

```bash
bash /Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/wrap-up-cycle/scripts/london-timestamp.sh
```

Read the timestamp literal (e.g. `2026-07-13T14:22:07+01:00`) from stdout. Then, for each approved project, substitute the `{{ISO timestamp}}` placeholder in the secretary's `draftBody` with that literal value — this gives you the **finalized body**. Keep the finalized body in memory for Step 4 byte-identity comparison.

`mcp__linear__save_status_update` — one call per approved project. Required arg shape (schema drift note: this MCP tool uses `type` + `project`, NOT `projectId`):

- `type`: `"project"` (this skill never posts initiative updates).
- `project`: uuid from the manifest.
- `health`: Linear enum — `onTrack` / `atRisk` / `offTrack` (from the Step 3 form).
- `body`: the **finalized body** (heading line with real timestamp + secretary bullets). Never re-render or edit the bullets — only substitute the timestamp placeholder.

Capture the returned URL, `id`, and `createdAt` for the tally + Step 4 verification handoff. Never call `update_*` or `delete_*` variants — this skill only creates new updates.

## Step 4 — Verify (main thread)

Only runs when the user opts in at the Step 4 gate in [SKILL.md § Step 4](../SKILL.md#step-4--verify-posted-updates-opt-in). The full workflow — checks, benchmarks, report format, failure modes — lives in [verify.md](verify.md); this section only documents the read call.

`mcp__linear__get_status_updates` (same schema drift as `save_status_update` — use `type` + `project`, NOT `projectId`):

- `type`: `"project"`.
- `project`: uuid from the Step 3 write.
- `limit`: 3 (most recent is enough; buffer in case someone else posted concurrently).

Match the update by `id` captured from Step 3; fall back to most-recent-by-`createdAt` if the returned list doesn't include that `id`. Extract `body`, `health`, `createdAt` and hand off to the checks in [verify.md § Benchmarks](verify.md#benchmarks). No writes — never call `update_*` / `delete_*` to "fix" a bad post.
