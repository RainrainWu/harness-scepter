# Render format — check-todo report

Every team-cycle section: a header line + one **table per project**. Rows flatten the parent → in-cycle issue → sub-issues/blockers tree using `└─` / `├─` indent inside the **Title** column. In-cycle Rain-assigned issues have **bold IDs**; context rows (parent outside cycle, upstream blocker, related, duplicate) have plain IDs and italic status with a role tag.

## Template

```markdown
## Cycle <N> — <start>–<end> (<Team>)
**<X> issues** · todo <a> · in progress <b> · blocked <c> · done <d>

### <Project name>

| ID | Title | Status | Priority |
|---|---|---|---|
| DOCS-1045 | More Lightweight Backfill based on ES Partial Updates | _Backlog · out of cycle_ | — |
| **DOCS-1049** | └─ Support Partial Updates in ES Gateway Index Utility | Todo | Medium |
| **DOCS-1010** | Look After the DB Recreation … | Blocked | — |
| PLAT-1521 | ├─ 🚧 Re-encrypt arize-phoenix-db with customer-managed KMS key | _Ready · blocker_ | — |
| PLA-17 | └─ 🚧 Fix KMS key mixup on tfm-aws-rds-postgres | _Blocked · blocker_ | — |
| **DOCS-806** | Migrate Legacy Search Usages to Type Agnostic Indexes | In Review | — |
| **DOCS-846** | └─ Re-target Queries against Legacy Indexes to New Generic Search Endpoint | In Review | — |

---
### Carry-overs from previous cycle        ← omit section if none

| ID | Title | Status | From |
|---|---|---|---|
| **DOCS-077** | <title> | <status> | Cycle <N-1> |

---
### Sentry — elasticsearch-ingestion (unresolved, last 7d)

| Issue | Title | Type | Events / Users | Last Seen | Env |
|---|---|---|---|---|---|
| **ELASTICSEARCH-INGESTION-4F** | <title> | error | 1,243 / 18 | 2h ago | prod |
```

## Rendering rules

- **In-cycle rows** — bold ID, plain status, priority shown when set.
- **Context rows** (parent outside cycle, upstream blocker, related, duplicate) — plain ID, status wrapped in italic + role tag (`out of cycle`, `blocker`, `related`, `duplicate`); priority = `—`.
- **Tree indent** in the Title column using `└─` (last child) / `├─` (has siblings). Nest: parent → in-cycle → sub-issues → blockers. One indent step per depth level.
- **Emojis** reserved for blocker rows only (`🚧`). No other emoji inside the tables.
- **Sentry section always renders.** Zero unresolved → single line `No unresolved issues in the last 7 days. 🎉` in place of the table.
- **Volume cap:** ~30 issues total across all projects. If truncated, add `_… N more issues collapsed_` beneath the affected project.
- Linear identifiers never linked; status text verbatim from Linear.
