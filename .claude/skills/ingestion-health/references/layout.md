# Layout contract

What the **skill** renders; judging and the data shape are [verdict.md](verdict.md). **A contract, not a
suggestion:** two runs of the same tier must diff cleanly, so slots are numbered and never reordered, sort orders
are absolute, and a slot with nothing to show is **dropped — never reordered around, never given a placeholder**.

## 1. House style

- **Block order in every section:** heading (+ `service-wide` badge) → sub-header → tiles → inline sentence →
  chart → table → takeaway. A block with no content is omitted; survivors keep this order.
- **Tiles** = big number + label + one sub-line (threshold, denominator, peak) — all three, always.
- **A chart must show shape a table can't** (trend, proportion, distribution); restating a few values as bars is
  duplication with extra ink. Charts are **inline SVG** — the CSP blocks external scripts, styles, fonts, images.
  **Status colour is semantic**, separate from the accent, always paired with a text label.
- **Formatting:** thousands separators, rates and % 1 dp, ISO timestamps, durations `2h 14m`, `tabular-nums` in
  every numeric column. Wide content scrolls in its own `overflow-x: auto`.
- **Terse copy — an instrument panel, not a write-up:** one sentence per takeaway and per empty state; no
  paragraphs, no restating a tile's number, no explaining a threshold. **A state sentence replaces the takeaway in
  its slot** (last, after the table) — never both.
- **Every figure appears once, in the section that owns it:** the rate in `errors`, the depth in `queues`, the
  markers in `throughput`; `health` carries the judgement, never a copy of another section's tiles. Never render
  what the agent didn't return — an absent signal is stated as absent, never inferred.

## 2. Page frame

**Masthead:** service eyebrow → the page question as `<h1>` → run-line of **six items in this order**: 1 env ·
2 window (`FROM → TO`) · 3 tier (`Nh of the Nh tier`) · 4 bucket · 5 scheme · 6 `scanned <ts>`. An anchor gap over
one bucket is a warning strip beneath it, never a footnote.

**Footer, fixed order:** 1 probe lookback + bucket + anchor gap + `degraded` · 2 window and anchoring +
`scanned_at` · 3 scheme scoping · 4 the three untracked signals and why · 5 any query note · 6 the read-only
transport line. Only 5 may be absent.

**Scheme scoping is partial and must look partial** — it narrows `errors` alone
([scoping.md § 4](scoping.md#4-what-scheme-narrows--and-what-it-cannot)), so while a filter is active every other
section carries a `service-wide` badge; otherwise a calm queue reads as *their scheme's* queue.

## 3. The four sections, in this order

| # | Section | Tiles (ordered) | Chart | Table columns (ordered) | Row order / sort | Takeaway |
|---|---|---|---|---|---|---|
| 1 | `health` | none — it judges, it doesn't report | none | `Signal` · `Value` · `Result` · `Note` | fixed: Errors, Success markers, Queues, Anomalous terminations — never by result | verdict, period, deciding signal |
| 2 | `errors` | 1 Total errors (sub: tier's GREEN band) · 2 Error rate (`YELLOW starts at 1/h`) · 3 Peak bucket (`at <ts>`) · **last** Anomalous terminations (`OOMKilled N · exit code N`) | only when total > 0: column per bucket, chronological, errors/h, labelled 5/h reference line, peak emphasised | `Bucket start` · `Errors` · `Per hour` · `≥ threshold` (+ `Scheme` when filtered) | `Errors` desc, ties `Bucket start` asc; 10 rows then one `… N more buckets` row with the combined count; `unattributed` last | rate and burst as two figures |
| 3 | `queues` | none | none — four rows is not a magnitude comparison | `Queue` · `Depth (last)` · `Peak` · `Oldest age` · `Peak age` · `State` | fixed: dlq, standard, prioritized, backfill — all four every run, never by depth | worst queue and its state, not its digits |
| 4 | `throughput` | 1 Success markers (`N/h`) · 2 Reuse % (`R/T chunks`) · 3 Re-inference events (`test / experiment`) | only with embedding events: 100%-wide stacked bar per model, reused vs. freshly-inferred, labelled with the % | **A** `Event` · `Count` · `Per hour`; **B** `Model` · `Reused` · `Total chunks` · `Reuse %` | A fixed: `finished processing batch`, `consumed events from queue`. B by total desc | marker total plus reuse %, flagging reuse under 80% on non-experiment traffic |

**`health` `Value` is the verdict-relevant state, not the owning section's figure** — `static residue`, not
`DLQ 294`. Hero: verdict word at display size, semantic colour **and** label, sub-line `N of 4 signals clean ·
<deciding signal>`.

### Drop rules — the only permitted deviations

- **Anomalies hold the last `errors` slot, always rendered, zero included** — the one signal nothing else surfaces,
  so its absence must be visible. **Zero errors drops slots 2 and 3**; slot 1 and the last slot never move.
- **Anomalies > 0 adds one inline sentence** (never a table): count, kinds, newest timestamp — `2 anomalous
  terminations — OOMKilled at 2026-08-20T04:12Z (newest), exit code 137 at 2026-08-19T22:41Z`. Past three, the
  newest plus the count.
- **Zero errors** replaces chart and takeaway with one sentence: "no error lines in window; chart omitted" plus
  whether success markers are present — what separates healthy silence from a stalled consumer.
- **`queues` at `1h`** drops `Peak` and `Peak age` **together**, with the reason stated. `Sent` is never a column
  (empty for three of four rows); its figure folds into the DLQ state cell — `static residue (0 sent)` /
  `growing (N sent)`.
- **Absent embeddings** drop `throughput` slots 2 and 3 together, with the chart and Table B — both are
  embedding-derived, so the row is all three or slot 1 alone. Reuse is then **unknown, never 0%**, said once.
