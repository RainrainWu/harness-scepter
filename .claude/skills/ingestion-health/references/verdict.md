# Verdict rules and the agent hand-off

What the **agent** needs: how to judge, what shape to return. Rendering is [layout.md](layout.md), scope
[scoping.md](scoping.md), fetching [queries.md](queries.md).

## 1. Thresholds

Every threshold is **two rules, tripping if either fires**: **rate** = `total ÷ window hours` (sustained) and
**burst** = worst bucket as per-hour (spike) — without burst, `2w` averages a four-hour outage into GREEN.

| Tier | GREEN | YELLOW | RED |
|---|---|---|---|
| `1h` | 0 | 1–4 | ≥5 |
| `24h` | ≤23 | 24–119 | ≥120 |
| `72h` | ≤71 | 72–359 | ≥360 |
| `2w` | ≤335 | 336–1,679 | ≥1,680 |

**At any tier** a bucket of ≥5 errors/h is at minimum YELLOW; one holding `Traceback` lines is RED.

## 2. The four signals

- **GREEN** — rate <1/h with no burst ≥5/h AND ≥1 success marker AND queues calm (DLQ ~0, backlog and oldest-age
  not climbing, backfill near-empty or expected) AND no anomalous termination.
- **YELLOW** — exactly one soft signal: no success markers (a quiet period, not proof of breakage); OR rate 1–5/h
  or a burst ≥5/h with markers present; OR static DLQ residue; OR backlog elevated but draining; OR one termination.
- **RED** — rate ≥5/h; OR a burst ≥5/h with `Traceback`; OR no log lines at all; OR DLQ growing
  (`NumberOfMessagesSent > 0`); OR backlog AND oldest-age both climbing past ~2h; OR ≥2 anomalous terminations.

**Anomalous terminations = `OOMKilled` or non-zero `exit code`.** Nothing else stands in for this: ECS replaces a
killed task within the window, so a consumer OOM-looping all day leaves every other reading clean. Absence is
`none observed in logs`, never "no crashes" — a stopped-reason that never reached the log stream is invisible here.

**Three deliberate exclusions** — no query, no section, no band clause for any: *deploy restarts* (a release is not
a finding), *task count* (autoscaling makes `running != desired` a scale event), *repeated document UUIDs* (a
backfill reprocesses by design, so no threshold separates a redrive loop from healthy work).

**Tier caveats, rendered not skipped:** `1h` cannot evaluate the backlog rule — return `not evaluable at 1h`; a
GREEN long tier says nothing about the last few minutes when the anchor gap is large.

## 3. Hand-off shape

**Data, not prose** — one ```json block per section plus one `meta`; the skill computes nothing it wasn't given.
`anomalies` stays its own block though the page renders it inside `errors`: the agent reports signals, the skill
decides layout.

```json
{"section": "health", "verdict": "YELLOW",
 "inputs": [{"name": "error rate", "value": "2.1/h", "pass": false, "note": "1–5/h band"}]}
{"section": "errors", "total": 25, "rate_per_hour": 2.1, "peak_per_hour": 6.0,
 "peak_bucket": "2026-08-18T09:00:00Z", "scheme_filter": ["primary"], "unattributed": 2,
 "series": [{"bucket": "2026-08-18T09:00:00Z", "count": 6, "scheme": "primary"}],
 "representative": {"ts": "2026-08-18T09:14:02Z", "body": "Traceback …"}}
{"section": "queues", "rows": [{"queue": "dlq", "last": 3, "peak": 3, "oldest_age_s": 90000,
 "oldest_peak_s": 90000, "sent": 0, "state": "static residue"}]}
{"section": "throughput", "markers": [{"event": "consumed events from queue", "count": 412}],
 "embeddings": [{"model": "jina_v3", "reused": 800, "total": 842, "pct": 95.0}],
 "reinfer": [{"model": "jina_v3", "reason": "test", "count": 2}]}
{"section": "anomalies", "rows": [{"ts": "…", "kind": "OOMKilled", "note": null}]}
{"meta": {"env": "production", "window": "24h", "bucket": "1h", "probe_lookback": "48h", "start_iso": "…",
 "end_iso": "…", "anchor_gap_s": 0, "schemes": ["primary"], "scanned_at": "…", "degraded": []}}
```

`errors.series` carries **every** bucket including zeros; `queues.rows` all four even at zero (`sent` null for
non-DLQ); `throughput` is three records in one block, never split. An unfetchable section returns
`{"section": …, "error": "<one-liner>"}`; `meta.degraded` lists any coarser re-run.
