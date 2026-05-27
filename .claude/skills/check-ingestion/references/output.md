# Verdict + report reference — check-ingestion

How to interpret the five queries from `queries.md` and shape the output. One env per invocation — the skill asks the user first.

## Verdict rules

Decide one of:

- **GREEN** — `RunningTaskCount == DesiredTaskCount` AND zero `error`-level lines AND at least one success-marker event observed in the window.
- **YELLOW** — tasks healthy but **no** success markers in the window (could be a quiet period — say so explicitly, don't claim broken), OR a handful (<5) of recoverable errors with success markers still present.
- **RED** — `RunningTaskCount < DesiredTaskCount`, OR `Traceback` / `error` lines dominate, OR no log lines at all in the window (silent failure).

## Embedding reuse health framing

Healthy steady-state is dominated by reuse — most events are republishes with unchanged text. A sudden swing to ~100% re-inference for non-experiment ingestions is a signal:

- `text_hash` computation broke
- primary-index lookup is failing
- upstream content actually changed

Mention this only when the ratio is notable; otherwise just include the bare counts.

## Report shape

Keep the whole report under ~15 lines. State the resolved window (anchored at the most recent log entry — see SKILL.md critical rule 5) on the line below the header:

```text
### es-ingestion-consumer — {env}
Window: {start_iso} → {end_iso} ({window} ending at last log entry)

**Verdict:** GREEN | YELLOW | RED
- tasks: running N / desired N
- success markers: <e.g. "consumed events from queue ×42, indexed N vectors ×17">
- embeddings: reuse ×R / re-infer ×M (R/(R+M) = X%)   # omit line if both are 0
- errors: <count or "none">; if any, include 1 representative line
- restarts: <yes/no, with timestamp if yes>
```

If no logs existed in the last 24h, swap the Window line for `Window: {start_iso} → {end_iso} ({window} ending at now — no logs in last 24h)` and the verdict is RED by definition.

Close with **one** verdict sentence (e.g. "ingestion looks healthy" or "{env} is degraded — N tasks down, see Traceback at {ts}"). No diagram dumps, no full log lines except the one representative error line.

If the user asks a follow-up ("why?" or "now check the other env"), dig deeper with further queries or spawn another invocation — but the default flow stops at the report.
