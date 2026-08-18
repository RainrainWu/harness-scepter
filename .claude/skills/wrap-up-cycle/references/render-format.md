# Display templates

Every user-visible surface Rain sees during `/wrap-up-cycle`: snapshot tables + per-project activity blocks with milestone headers. The Linear-update body (`draftBody`) posted to Linear has its OWN canonical spec — see [pulse-format.md](pulse-format.md). Flow control lives in [SKILL.md](../SKILL.md).

## Emoji glyphs

Unknown state/priority → emit label verbatim with no glyph.

**Status** (Linear state → glyph):
- 📥 Backlog · 📝 Todo, Unstarted · 🔄 In Progress · 👀 In Review · 🚫 Blocked · ✳️ Ready · ✅ Done, Completed · ❌ Canceled · 🔍 Triage

**Priority** (Linear priority → dot):
- 🔴 1 Urgent · 🟠 2 High · 🟡 3 Medium · 🔵 4 Low · ⚪ 0 No priority (render as `—` when absent)

Cell format: `<emoji> <label>`. Blocked-issue Status cells append `· 🚧×<N>` where N is the unresolved `blockedByRelations` count.

## Milestone header

Each project's `###` header includes its current milestone when set:

`### <Project Name> · 🎯 <milestone name> → <YYYY-MM-DD>`

No upcoming milestone (`milestone: null` in the JSON) → omit the `· 🎯 …` suffix. Same header shape appears in the snapshot table AND the activity block.

## Snapshot report

Emitted inside the secretary's `snapshotReport`. Layout: cycle header + counter line → one table per project → optional carry-overs table.

```markdown
## Cycle <N> — <startsAt>–<endsAt> (Retrieval)
**<X> issues** · 📝 <a> · 🔄 <b> · 👀 <c> · 🚫 <d>

### <Project Name> · 🎯 <milestone> → <YYYY-MM-DD>

| ID | Title | Status | Priority |
|---|---|---|---|
| DOCS-1045 | <parent title> | _📥 Backlog · out of cycle_ | — |
| **DOCS-1049** | └─ <in-cycle child title> | 📝 Todo | 🟡 Medium |
| **DOCS-1010** | <blocked issue> | 🚫 Blocked · 🚧×2 | 🟡 Medium |

### Carry-overs from previous cycle    ← omit when empty

| ID | Title | Status | From |
|---|---|---|---|
| **DOCS-077** | <title> | 🔄 In Progress | Cycle <N-1> |
```

**Row rules** — **in-cycle** rows: bold ID, `<emoji> <label>` cells (Status appends `· 🚧×<N>` when blockers exist; Priority `—` when unset). **Context rows** (parent outside cycle, related): plain ID, italic `_<emoji> <label> · <role>_` Status, Priority `—`. **Tree indent** in Title: `└─` last-child / `├─` sibling; nest parent → in-cycle → sub-issues. Blockers NEVER appear as rows — only as the `🚧×N` marker. **Header counters** use status emojis: `📝 <n> · 🔄 <n> · 👀 <n> · 🚫 <n>`. **Volume cap** ~30 issues; if truncated add `_… N more issues collapsed_` under the affected project.

## Activity block (per project)

```markdown
## <Project Name> · 🎯 <milestone> → <YYYY-MM-DD>

🚧 **Blockers**
- **<TICKET-ID>** <title> · <status-emoji> <label> · <priority-emoji> <label> — <reason>

**This week**
- <verb-led intent bullet>

**Next week**
- <verb-led intent bullet>
```

The activity block IS the on-screen preview; the same body (minus the `## …` header line) is what Step 3c posts to Linear as `draftBody`. Section headers, bullet caps, priority ordering, blocker-vs-prose bullet rules, and empty-state italics are all defined in [pulse-format.md § Canonical body shape](pulse-format.md#canonical-body-shape) and [pulse-format.md § Structural rules](pulse-format.md#structural-rules). Do NOT duplicate those rules here — read them there.

## draftBody (posted to Linear)

`draftBody` = the activity block above, minus the `## <Project Name> · 🎯 …` header line. Must conform byte-for-byte to [pulse-format.md § Canonical body shape](pulse-format.md#canonical-body-shape) — that spec is the source of truth. Step 4 verify enforces it via [verify.md](verify.md).

## Tally line (Step 3c)

Rendered by the main thread after `save_status_update` completes for the batch, on ONE line:

```
Posted N/M projects: <name1> (<health1>), <name2> (<health2>). Skipped: <name3>. Blockers still open: <count> across <M> projects.
```

- `N` = successful posts; `M` = total projects picked in Step 3a; `<health>` is the `onTrack` / `atRisk` / `offTrack` value from Step 3b.
- `Skipped:` clause is omitted when nothing was skipped.
- **Blocker count** = total bullets across all `🚧 **Blockers**` sections in the picked-projects' `activityBlock` (not just the posted ones). `M` in that clause is the number of picked projects that had at least one blocker.
- Always emit, even when N=0 (`Posted 0/M projects: … Blockers still open: 0 across 0 projects.`).
