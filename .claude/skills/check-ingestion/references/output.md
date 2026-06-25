# Verdict + report reference — check-ingestion

How to interpret the six signals from `queries.md` (four log queries + ECS task metrics + SQS queue metrics) and shape the output. One env per invocation — the skill asks the user first.

## Verdict rules

Decide one of (logs + ECS tasks + SQS queues all feed the verdict):

- **GREEN** — tasks running == desired AND zero `error` lines AND ≥1 success marker AND queues calm (DLQ flat at/near 0, no climbing backlog or oldest-age, backfill queue near-empty or expected-depth-during-known-backfill) AND no UUID looping (all UUIDs ≤ 2 inference hits in the window).
- **YELLOW** — tasks healthy but one soft signal: no success markers (could be a quiet period — say so, don't claim broken); OR <5 recoverable errors with success markers present; OR static (non-growing) DLQ residue; OR elevated standard backlog that's draining / oldest-age stable (catching up under load); OR one or more UUIDs at 3–4 inference hits (suspicious but not confirmed).
- **RED** — tasks running < desired; OR `Traceback`/`error` lines dominate; OR no log lines at all (silent failure); OR DLQ actively growing (`NumberOfMessagesSent > 0`); OR backlog AND oldest-age both climbing past ~2 hours without draining (consumer stuck); OR any UUID with ≥ 5 inference hits in the window (confirmed infinite loop — report the UUID).

## SQS queue health framing

- **DLQ** — the loudest signal; empty is the only fully-healthy state. *Growing* (new `NumberOfMessagesSent`) = active failures (RED); *static residue* (depth, no new sends) = old un-redriven failures (YELLOW, flag it).
- **Prioritized queue** should be near-empty (drained first) — sustained depth means the consumer isn't pulling; check the task count.
- **Standard queue** depth alone is just load; depth *and* oldest-age both climbing = consumer falling behind.
- **Backfill queue** (`elasticsearch_ingestion_backfill-queue`) should be near-empty when no backfill is running; depth during an active backfill is expected and not a flag on its own. Check whether a backfill is in progress before escalating.
- Cross-check success markers: high backlog + healthy markers = catching up (YELLOW); + zero markers = stuck (RED).

Report all four queues even at zero, but expand detail only when something's flagged.

## Embedding reuse health framing

Healthy steady-state is dominated by reuse — most events are republishes with unchanged text. A sudden swing to ~0% reuse for non-experiment ingestions is a signal:

- `text_hash` computation broke
- primary-index lookup is failing
- upstream content actually changed

The reuse ratio comes directly from the "reused embeddings at chunk level" log: `sum(reused) / sum(total) × 100` across all events in the window. Report it per model (e.g. `jina_v3: 95% reuse (×800/842 chunks)`). "inferring embeddings" events (reason `"test"` or `"experiment"`) indicate test/experiment scheme runs — expected to be rare on production; non-zero counts are not a failure but worth noting. Always include the Embeddings row — it is a critical signal. Flag in the Notes column when reuse ratio drops below ~80% on non-experiment traffic, or an unexpected model appears.

## Report shape

Keep the whole report compact. State the resolved window (anchored at the most recent log entry — see SKILL.md critical rule 5) on the line below the header, then render the signals as a Markdown table:

```text
### es-ingestion-consumer — {env}
Window: {start_iso} → {end_iso} ({window} ending at last log entry)

**Verdict:** GREEN | YELLOW | RED

| Signal | Value | Notes |
|---|---|---|
| Tasks | running N / desired N | flag if running < desired |
| Queue · prioritized | {V} | should be near-zero |
| Queue · standard | {V} | call out climbing vs. flat/draining |
| Queue · backfill | {V} | near-zero outside backfill runs; depth OK during active backfill |
| Queue · DLQ | {V} (sent {S} this window) | growth = RED; static residue = YELLOW |
| Oldest message | {age} | flag if past ~2 hours |
| Success markers | {e.g. consumed events ×42, indexed N vectors ×17} | — |
| Embeddings | {model}: reuse X% (×R/T chunks reused) [· test/experiment re-infer ×M if any] | always include; flag if reuse <80% on non-experiment traffic |
| Loop suspects | {top UUID ×N} or none | RED if ≥5 hits; YELLOW if 3–4 |
| Errors | {count or "none"} | 1 representative line if any |
| Restarts | {yes/no} | timestamp if yes |
```

Use the **Notes** column only to flag something — leave it `—` when the signal is clean, so the eye lands on what's wrong. Always include the Embeddings row. Keep cell text short; the one representative error line can go in its own fenced block under the table if it's too long for a cell.

If no logs existed in the last 24h, swap the Window line for `Window: {start_iso} → {end_iso} ({window} ending at now — no logs in last 24h)` and the verdict is RED by definition.

Close with **one** verdict sentence below the table (e.g. "ingestion looks healthy" or "{env} is degraded — N tasks down, see Traceback at {ts}"). No diagram dumps, no full log lines except the one representative error line.

If the user asks a follow-up ("why?" or "now check the other env"), dig deeper with further queries or spawn another invocation — but the default flow stops at the report.
