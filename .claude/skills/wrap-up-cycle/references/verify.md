# Verification workflow

Step 4 of `/wrap-up-cycle`. Opt-in — only runs when the user answers `Yes` at the `AskUserQuestion { header: "Verify?" }` gate in [SKILL.md § Step 4](../SKILL.md#step-4--verify-posted-updates-opt-in).

This file specifies HOW to fetch and check. The format being checked lives in [pulse-format.md](pulse-format.md). Flow control lives in [SKILL.md](../SKILL.md). No writes ever — verify only reads and reports.

## Read call (per posted project)

`mcp__linear__get_status_updates` (schema drift — use `type` + `project`, NOT `projectId`; see [read-linear.md § Step 4](read-linear.md#step-4--verify-main-thread) for the same note on the write path):

- `type`: `"project"`.
- `project`: uuid captured from the Step 3c write.
- `limit`: 3 (most recent is enough; buffer in case someone else posted concurrently).

Match the returned update by the `id` captured in Step 3c. Fall back to most-recent-by-`createdAt` if that `id` isn't in the returned list. Extract `body`, `health`, `createdAt`.

## Benchmarks

Run in order per project; each records ✅ or ❌ with a specific reason. A ❌ in an earlier check does NOT skip later checks — report everything wrong in one pass.

1. **Existence** — fetched update MUST exist AND `createdAt` MUST be within the last 5 minutes. Else `❌ not found`.
2. **Byte-identity** — fetched `body` MUST equal the **finalized body** sent in (raw string equality; no whitespace normalisation). The finalized body is the secretary's `draftBody` with `{{ISO timestamp}}` already substituted per [read-linear.md § Step 3](read-linear.md#step-3--write-main-thread) — compare against that, NOT the raw placeholder form. Else `❌ body drifted` + unified-diff of the first differing line ±1 context.
3. **Structural** — parse against [pulse-format.md § Structural rules](pulse-format.md#structural-rules), which are numbered 1–8. Any deviation → `❌ format:<rule#> — <specific violation>`, e.g. `❌ format:4 — Next week has 4 bullets`. Rule 1 (heading line) catches unsubstituted placeholders — if `{{ISO timestamp}}` reaches Linear, that's `❌ format:1 — placeholder not substituted`.
4. **Health** — fetched `health` MUST equal the value picked in Step 3b. Mismatch → `❌ health drifted (posted=<x> · picked=<y>)`.

## Report block

Rendered after the Step 3c tally, before end of turn:

```markdown
### Verification
- **<Project A>** ✅ posted correctly · 3 sections · 2 + 3 + 3 bullets · health=onTrack
- **<Project B>** ❌ format:3 — Next week has 4 bullets (max 3)
```

Trailing summary line:

- All checks ✅ → `All posts verified.`
- Any ❌ → `<K>/<N> posts have issues — inspect above.`

## Failure modes

| Situation | Action |
|---|---|
| Step 4 offered, user picks `No` | End turn silently after tally; no verification block |
| `get_status_updates` returns empty list | Mark project `❌ not found`; continue with the other projects |
| `get_status_updates` errors on one project | Print `❌ read failed: <error>` for that project; continue with the rest |
| Verification finds format violations | Report only; do NOT re-post; do NOT auto-fix — the reporting is the whole point of this step |
| All checks pass | Emit the report block + `All posts verified.` |
