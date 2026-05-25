# Verdict + report reference — check-ingestion

How to interpret the five queries from `queries.md` and shape the output.

## Verdict rules

Per env, decide one of:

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

Keep the whole report under ~20 lines:

```
### es-ingestion-consumer — last {window}

**staging:** GREEN | YELLOW | RED
- tasks: running N / desired N
- success markers: <e.g. "consumed events from queue ×42, indexed N vectors ×17">
- embeddings: reuse ×R / re-infer ×M (R/(R+M) = X%)   # omit line if both are 0
- errors: <count or "none">; if any, include 1 representative line
- restarts: <yes/no, with timestamp if yes>

**prod:** GREEN | YELLOW | RED
- … same shape …
```

Close with **one** verdict sentence (e.g. "ingestion looks healthy in both envs" or "prod is degraded — N tasks down, see Traceback at {ts}"). No diagram dumps, no full log lines except the one representative error line.

If the user asks a follow-up ("why?"), dig deeper with further queries — but the default flow stops at the report.
