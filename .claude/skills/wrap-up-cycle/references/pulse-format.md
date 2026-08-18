# Linear update format

The canonical shape of every status update body posted by `/wrap-up-cycle`, plus the content-selection rules that populate it. This file specifies WHAT the update body looks like; the flow that produces + posts it lives in [SKILL.md](../SKILL.md); the workflow that verifies it against this spec lives in [verify.md](verify.md).

## Buckets + aggregation

Reuse the deduped current-cycle issue set from Step 1. Per project:

- **`progress`** (→ `**This week**`) — `updatedAt >= WINDOW_START`. Ranked by (a) priority (1=Urgent → 4=Low; 0 last), (b) recent `updatedAt`. Linear bumps `updatedAt` on state moves and edits (not on standalone comments — accepted trade-off).
- **`blockers`** (→ `🚧 **Blockers**`) — no time filter; state name contains "Blocked" OR unresolved `blockedByRelations`. Ranked by (a) priority, (b) blocker count.
- **`plan`** (→ `**Next week**`) — currently open (`state.type in unstarted | started | backlog`), ranked by (a) priority (1=Urgent → 4=Low; 0 last), (b) recent `updatedAt`.

**Aggregate each bucket by `parent.id`:** 2+ Rain-scoped items sharing a parent → ONE parent-anchored bullet (paraphrase the parent title; no child TICKET-IDs). 1 item or no parent → its own bullet. Multiple parent-less issues that are thematically the same shipping unit (same feature slice, same infra migration) fold into one bullet too. Blockers keep TICKET-IDs even after aggregation (pick most-blocking child on collision).

**Cap 3 bullets POST-aggregation per section.** Higher-priority parents win the slots; drop the tail silently. Applies to Blockers / This week / Next week alike.

## Canonical body shape

Every `draftBody` sent to `mcp__linear__save_status_update` MUST conform. Single markdown string, no leading/trailing whitespace, no `## <Project> · 🎯 …` header line (Linear already knows the project):

```markdown
> This update was summarized by Rain's Claude Agent at {{ISO timestamp}}   ← required first line; placeholder substituted at Step 3c write time

🚧 **Blockers**          ← required IFF any blocker exists; first when present
- <blocker bullet 1>
- <blocker bullet 2>
- <blocker bullet 3>

**This week**            ← always present
- <progress bullet 1>
- <progress bullet 2>
- <progress bullet 3>

**Next week**            ← always present, always last
- <plan bullet 1>
- <plan bullet 2>
- <plan bullet 3>
```

The secretary emits `draftBody` with the **literal placeholder** `{{ISO timestamp}}` in the heading — do NOT stamp a timestamp at render time. The main thread substitutes it with a fresh `Europe/London` ISO 8601 timestamp at Step 3c write time (see [read-linear.md § Step 3](read-linear.md#step-3--write-main-thread)).

## Structural rules

Numbered so [verify.md](verify.md) can cite them (`❌ format:<n>`). All must hold for a posted body to pass verification:

1. **Heading line** — first line MUST match `> This update was summarized by Rain's Claude Agent at <ISO 8601 timestamp>`. The timestamp is a full `YYYY-MM-DDTHH:MM:SS[+-]HH:MM` (or `Z`) value — no `{{ISO timestamp}}` placeholder may reach Linear. Followed by exactly one blank line, then the first section.
2. **Section count** — exactly 2 (`This week`, `Next week`) when no blockers, or exactly 3 (`Blockers`, `This week`, `Next week`) otherwise. No extra sections, no reordering.
3. **Section headers** — literal strings `🚧 **Blockers**`, `**This week**`, `**Next week**`. Case-sensitive, emoji-sensitive.
4. **Bullet count per section** — min 1, max 3. Higher-priority items first.
5. **Blocker bullets** — MUST start with `- **<TICKET-ID>**`, include `<status-emoji> <label>` and `<priority-emoji> <label>`, end with `— <reason>`. Example: `- **DOCS-1010** Look After the DB Recreation … · 🚫 Blocked · 🟡 Medium — waiting on Platform team for KMS key permission`.
6. **This week / Next week bullets** — prose intent lines. NO TICKET-IDs (`DOCS-\d+`), NO emojis, NO PR numbers (`#\d+`), NO `.py`/`.ts`/`.md` file paths, NO class/function names.
7. **Empty-state single bullets** — allowed and count as 1 bullet:
   - `_No qualifying activity in the window._` under `**This week**` when `progress` is empty.
   - `_Nothing queued — pick up new work or close the project._` under `**Next week**` when `plan` is empty.
8. **Separator** — a single blank line between the heading and the first section; a single blank line between sections; no extra blank lines within a section; no trailing newline beyond the last bullet.

## Format-side failure modes

Flow-level failure modes (picker cancellations, save errors, verify opt-out) live in [SKILL.md § Failure modes](../SKILL.md#failure-modes) and [verify.md § Failure modes](verify.md#failure-modes).

| Situation | Action |
|---|---|
| Zero bullets across all three buckets for a project | Secretary returns `draftBody: null` for that project; SKILL.md drops it from the Step 3a picker |
| Blocker exists but no reason available | Fall back to `— reason unknown` in the blocker bullet |
| Emoji rendering unavailable in a title | Keep the literal emoji character; do not swap for markup |
