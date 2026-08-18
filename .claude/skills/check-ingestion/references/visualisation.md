# Visualisation — the output contract

## Rates and bursts, never raw counts

Output only; scope is [scoping.md](scoping.md), fetching is [queries.md](queries.md).
A count means nothing without its window — five errors in an hour is an incident, five in a fortnight is healthy.
Every count threshold is two rules and trips if **either** fires: **rate** = `total ÷ window hours` (sustained
problem) and **burst** = worst bucket normalised to per-hour (spike). Without burst, a `2w` window averages a
four-hour outage away and reports GREEN. Derived error bands (GREEN / YELLOW / RED): `1h` 0 / 1–4 / ≥5 · `24h` ≤23 /
24–119 / ≥120 · `72h` ≤71 / 72–359 / ≥360 · `2w` ≤335 / 336–1,679 / ≥1,680. **At any tier**, a bucket of ≥5 errors/h
is at minimum YELLOW; one holding `Traceback` lines is RED.

## Verdict rules

- **GREEN** — running == desired AND error rate <1/h with no burst ≥5/h AND ≥1 success marker AND queues calm (DLQ ~0, backlog and oldest-age not climbing, backfill near-empty or expected) AND every UUID ≤2 hits/h.
- **YELLOW** — tasks healthy, one soft signal: no success markers (say "quiet period", don't claim broken); OR rate
  1–5/h or a burst ≥5/h with markers present; OR static DLQ residue; OR backlog elevated but draining; OR a UUID at
  3–4 hits/h.
- **RED** — running < desired; OR rate ≥5/h; OR a burst ≥5/h with `Traceback`; OR no log lines at all; OR DLQ growing
  (`NumberOfMessagesSent > 0`); OR backlog AND oldest-age both climbing past ~2h; OR a UUID ≥5 hits/h.

**Tier caveats — state, never skip:** `1h` cannot evaluate the backlog rule (window shorter than its threshold) —
print `not evaluable at 1h`. On `72h`/`2w` restarts are expected deploys; only `OOMKilled` or a non-zero exit
escalates. A GREEN long tier says nothing about the last few minutes if the anchor gap is large.

## Signal framing

**Queues.** DLQ is loudest — empty is the only fully-healthy state; growing = active failures (RED), static residue =
old un-redriven failures (YELLOW). Prioritized should be near-empty; sustained depth means the consumer isn't pulling.
Standard depth alone is load; depth *and* oldest-age climbing is falling behind. Backfill depth is expected during a
run. Backlog + healthy markers = catching up (YELLOW); + zero markers = stuck (RED).

**Embeddings.** Healthy steady-state is dominated by reuse — most events are republishes with unchanged text. A swing
to ~0% on non-experiment traffic means broken `text_hash`, a failing primary-index lookup, or genuinely changed
content. Always include the row; flag reuse <80% on non-experiment traffic or an unexpected model. `inferring
embeddings` with reason `test`/`experiment` is rare on prod — note it, don't fail on it.

## Report shape — verbatim to the caller

```text
### es-ingestion-consumer — {env} · {window}
Window: {start_iso} → {end_iso} ({window} ending at last log entry)
[Quiet for {gap} since last log — only when the anchor gap exceeds one bucket]

**Verdict:** GREEN | YELLOW | RED

| Signal | Value | Notes |
|---|---|---|
| Tasks | running N / desired N | flag if running < desired |
| Queue · prioritized | {last} (peak {max}) | should be near-zero |
| Queue · standard | {last} (peak {max}) | climbing vs. flat/draining |
| Queue · backfill | {last} (peak {max}) | depth OK during active backfill |
| Queue · DLQ | {last} (sent {S}) | growth = RED; static residue = YELLOW |
| Oldest message | {last} (peak {max}) | flag past ~2h |
| Success markers | consumed events ×42, indexed N vectors ×17 | — |
| Embeddings | {model}: reuse X% (×R/T chunks) [· test re-infer ×M] | flag if <80% |
| Loop suspects | {UUID peak N/h, total M} or none | RED ≥5/h; YELLOW 3–4/h |
| Errors | {total} · {rate}/h · peak {peak}/h at {ts} | or "none"; 1 line if any |
| Restarts | {count} | expected on 72h/2w unless OOMKilled |
```
All four queues appear even at zero. `(peak {max})` on `24h`+ only; at `1h` the single value. **Notes** carries flags
only — `—` when clean. No probe hit within the lookback ⇒ the Window line reads `({window} ending at now — no logs in
last {lookback})`, verdict RED. A coarser-bucket re-run ⇒ name it (rate survives, peak loses resolution). Close with
**one** verdict sentence carrying the period — a clean `1h` says nothing about a slow leak, a clean `2w` nothing
about the last ten minutes.
