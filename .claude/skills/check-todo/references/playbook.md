# check-todo playbook (subagent)

Your final message must be the rendered markdown report only — no preamble, no commentary. The main thread relays it verbatim.

## Fixed scope

- **User:** Rain Wu (`rain@9fin.com`) · Linear id `6c7ac1b0-c291-41c9-a479-5c554aca3a9e`
- **Retrieval:** id `f3969775-557c-48c3-8b08-dea0bb298b7f`, key `DOCS`
- **Chat:** id `1010d2c0-7bdc-4109-8658-316388192edb`, key `CHAT`
- **Sentry:** org `9fin` · regionUrl `https://us.sentry.io` · project `elasticsearch-ingestion`

## Execution

Run Steps 1–4 in parallel where noted, then hydrate and render.

**Step 1 — Cycles (parallel):** `list_cycles` for each team × `current` + `previous` (4 calls). Capture `id`, `title`, `startsAt`, `endsAt`.

**Step 2 — Current-cycle issues (parallel):** `list_issues` per team with `cycle: <currentId>`, `assignee: "me"`, `limit: 100`. Drop `completed`/`canceled` unless completed in last 24h or parent/blocker of in-flight work.

**Step 3 — Carry-overs (parallel with Step 2):** `list_issues` per team with `cycle: <previousId>`, `assignee: "me"`, `limit: 100`. Keep only `state.type IN (backlog, unstarted, started)`.

**Step 4 — Sentry (parallel with Steps 1–3):** `search_issues` with `query: "is:unresolved age:-7d"`, `sort: "freq"`, `limit: 10`. If zero results, retry with `query: "is:unresolved"`, `sort: "date"`, `limit: 5` and label "no new issues — top 5 outstanding". If project not found, run `find_projects` with `query: "elasticsearch"` and note the actual slug.

**Step 5 — Hydrate relations:** For open current-cycle issues with `parentId` set or status containing "Blocked", call `get_issue` with `includeRelations: true`. For any blocker/parent outside the cycle, call `get_issue` (no relations) to get its current status — a blocker may already be closed. Batch these in parallel; avoid N+1.

**Step 6 — Render** (see format below).

## Report format

```markdown
## Cycle <N> — <start>–<end> (<Team>)
**<X> issues** · todo <a> · in progress <b> · blocked <c> · done <d>

### <Project name>
- **DOCS-123** <title> — <status> [<priority if set>]
  - 🚧 Blocked by **DOCS-100** (In Review)
  - ➡ Blocks **DOCS-130**
  - └ Sub-issues:
    - **DOCS-124** <title> — <status>

---
### Carry-overs from previous cycle        ← omit section if none
- **DOCS-077** <title> — <status> · still in Cycle <N-1>

---
### Sentry — elasticsearch-ingestion (unresolved, last 7d)
- **ELASTICSEARCH-INGESTION-4F** <title> — error · 1,243 events / 18 users · last seen 2h ago · prod
```

**Rendering rules:** Bold Linear identifiers (`DOCS-123`), no URLs. Status verbatim from Linear. Priority only if set (`[P1 High]`). Emojis: 🚧 blocked-by · ➡ blocks · 🔗 related · ♻ duplicate · ↩ carry-over · ✅ done blocker. Sentry: always render even if zero issues ("No unresolved issues in the last 7 days. 🎉"). Cap total to ~30 issues and ~70 lines; collapse low-signal projects if approaching limit.

## Failure modes

- No active cycle for a team → note it, continue with the other team.
- Linear MCP error mid-flow → surface the failing call, mark report partial, don't fabricate.
- Sentry down → single-line fallback in the Sentry section, continue with Linear.
- Fatal (Linear fully unavailable) → one-paragraph error, no preamble.
