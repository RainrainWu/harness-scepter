# Verdict + report reference — check-ingestion

How to interpret the six signals from `queries.md` (four log queries + ECS task metrics + SQS queue metrics) and shape the output. One env per invocation — the skill asks the user first.

## Verdict rules

Decide one of (logs + ECS tasks + SQS queues all feed the verdict):

- **GREEN** — tasks running == desired AND zero `error` lines AND ≥1 success marker AND queues calm (DLQ flat at/near 0, no climbing backlog or oldest-age).
- **YELLOW** — tasks healthy but one soft signal: no success markers (could be a quiet period — say so, don't claim broken); OR <5 recoverable errors with success markers present; OR static (non-growing) DLQ residue; OR elevated standard backlog that's draining / oldest-age stable (catching up under load).
- **RED** — tasks running < desired; OR `Traceback`/`error` lines dominate; OR no log lines at all (silent failure); OR DLQ actively growing (`NumberOfMessagesSent > 0`); OR backlog AND oldest-age both climbing past ~15 min without draining (consumer stuck).

## SQS queue health framing

- **DLQ** — the loudest signal; empty is the only fully-healthy state. *Growing* (new `NumberOfMessagesSent`) = active failures (RED); *static residue* (depth, no new sends) = old un-redriven failures (YELLOW, flag it).
- **Prioritized queue** should be near-empty (drained first) — sustained depth means the consumer isn't pulling; check the task count.
- **Standard queue** depth alone is just load; depth *and* oldest-age both climbing = consumer falling behind.
- Cross-check success markers: high backlog + healthy markers = catching up (YELLOW); + zero markers = stuck (RED).

Report all three queues even at zero, but expand detail only when something's flagged.

## Embedding reuse health framing

Healthy steady-state is dominated by reuse — most events are republishes with unchanged text. A sudden swing to ~100% re-inference for non-experiment ingestions is a signal:

- `text_hash` computation broke
- primary-index lookup is failing
- upstream content actually changed

Mention this only when the ratio is notable; otherwise just include the bare counts.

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
| Queue · DLQ | {V} (sent {S} this window) | growth = RED; static residue = YELLOW |
| Oldest message | {age} | flag if past ~15 min |
| Success markers | {e.g. consumed events ×42, indexed N vectors ×17} | — |
| Embeddings | reuse ×R / re-infer ×M ({X}%) | omit row if both are 0 |
| Errors | {count or "none"} | 1 representative line if any |
| Restarts | {yes/no} | timestamp if yes |
```

Use the **Notes** column only to flag something — leave it `—` when the signal is clean, so the eye lands on what's wrong. Omit the Embeddings row entirely when both counts are 0. Keep cell text short; the one representative error line can go in its own fenced block under the table if it's too long for a cell.

If no logs existed in the last 24h, swap the Window line for `Window: {start_iso} → {end_iso} ({window} ending at now — no logs in last 24h)` and the verdict is RED by definition.

Close with **one** verdict sentence below the table (e.g. "ingestion looks healthy" or "{env} is degraded — N tasks down, see Traceback at {ts}"). No diagram dumps, no full log lines except the one representative error line.

If the user asks a follow-up ("why?" or "now check the other env"), dig deeper with further queries or spawn another invocation — but the default flow stops at the report.
