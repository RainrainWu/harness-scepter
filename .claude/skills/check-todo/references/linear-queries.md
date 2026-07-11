# Linear queries — cycles, issues, carry-overs, hydration

All queries scoped to the two teams pinned in the playbook's Fixed scope. Run Steps 1–3 in parallel per team; Step 4 follows once Step 2/3 return so relation targets are known.

## Step 1 — Cycles (parallel)

`list_cycles` for each team × `current` + `previous` (4 calls total). Capture `id`, `title`, `startsAt`, `endsAt`.

## Step 2 — Current-cycle issues (parallel)

`list_issues` per team with `cycle: <currentId>`, `assignee: "me"`, `limit: 100`. Drop `completed`/`canceled` unless completed in last 24h or parent/blocker of in-flight work.

## Step 3 — Carry-overs (parallel with Step 2)

`list_issues` per team with `cycle: <previousId>`, `assignee: "me"`, `limit: 100`. Keep only `state.type IN (backlog, unstarted, started)`.

## Step 4 — Hydrate relations

For open current-cycle issues with `parentId` set or status containing "Blocked", call `get_issue` with `includeRelations: true`. For any blocker/parent outside the cycle, call `get_issue` (no relations) to fetch its current status — a blocker may already be closed. Batch these in parallel; avoid N+1.
