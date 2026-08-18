# Visualisation — the output contract

Every output instruction lives here; `s3-artifacts.md` and `es-indexes.md` cover fetching only.
`SKILL.md` Step 3 owns the publish mechanics (which skills to load, `Write` → `Artifact`, favicon,
title, path reuse) — this file owns what goes *on* the page.

## 1. House style

- **One screen per section**: header line, ≤1 tile row, ≤1 chart, one table (two only in `es-layout`,
  which merges two records), one takeaway sentence.
- **Tiles** = big number + label + one sub-line of context (share, denominator, all-time total).
- **Takeaway sentence** is computed from that section's own rows, never a restatement of the table.
- **Every section keeps its table**, even alongside a chart, even at one row.
- Charts are **inline SVG** — the CSP blocks every external script, style, font, and image.
- **Formatting**: thousands separators, GB 1 dp, % 1 dp, ISO dates; units in the header, not in cells.
- **Sorting**: S3 by count desc · years ascending · lifecycle buckets by size desc · property tables as listed.
- **Truncation is visible** — always a `… N more` row carrying the combined count and %.
- Wide tables scroll in their own `overflow-x: auto`; the page body never scrolls sideways.
- **Empty, zero, and error states render as their own section** with a one-line explanation.
- **Never render** the ES API key or any auth header, or anything an agent didn't return — an absent
  section is stated as absent, never inferred. Component templates are out of scope entirely.

## 2. Page frame

**Header** — env · index/bucket · each layer's scope · `scanned_at`, e.g. *"staging ·
type_agnostic-primary · ES: last quarter (2026-05-15 → 2026-08-15) · S3: 10,000-object sample"*.
Scope belongs here, not in a footnote.

**Order** — `s3-artifacts`, `es-template`, `es-layout`, `es-volume-by-year`, `xlayer-reconcile`.
Picker ids map 1:1; no selection ⇒ render all for that scope. The S3 layer is a single section, so
its scope has nothing to pick — selecting the layer selects the section.

**Scope badge** — every section states its own scope: `sample: 10,000 (29.5%)` on `s3-artifacts`,
`period: <window>` or `period: full` on the ES sections, both on `xlayer-reconcile`. Structural
sections (`es-template`, the ILM policy's phase definitions) are always `period: full`; windowed
count sections print the all-time total alongside so the share is legible.

## 3. Sections — exact content

### `s3-artifacts` — Ingested objects by type and sub-type

*`s3-artifacts.md` §0–§3 · sample-scoped.* The whole S3 layer, headline through sub-type.

**The mix is an estimate; the total is not** — the bucket is listed in full, then a systematic sample
is tagged. Say it in the sub-header, never a footnote: bucket · prefix ·
`sample: 10,000 of 33,900 (29.5%), ±1.0pp`, or `full scan` when `sampled == total`. Margin of error
is the 95% figure for a 50% proportion at that *n* (1k ≈ ±3.1pp · 10k ≈ ±1.0pp · 100k ≈ ±0.3pp),
stated once there rather than per row.

**Tiles:** Objects in bucket (exact, sub-line `N sampled (X%)`) · Document types (`largest: article
at N% ±Xpp`) · Untagged (`N% of sample`). `tag_reads_failed` is a one-line footnote **only when
non-zero** ("N tag reads failed, excluded from percentages") — it shrinks the denominator every
percentage uses, and is never folded into `(untagged)`.

**Chart:** horizontal **stacked** bars, one per `document_type` (total desc), segmented by
`document_sub_type`, labelled with its % of sample. Segments under 2% of a bar merge into `other`.
Unstacked when every type has one sub-type; no chart below 4 rows.

**Table** — hierarchical, types count-desc with their sub-types nested beneath, also count-desc:

| Document type | Sub-type | Sampled | % of type | % of corpus | Est. objects |
|---|---|---|---|---|---|
| **`article`** (type row) | `— all 4 —` | 275 | 100% | 66.3% | ~22,500 |
| ↳ | `news` | 170 | 61.8% | 41.0% | ~13,900 |

`Sampled` is the raw sample count — **never presented as a corpus count**. `Est. objects` is
`% of corpus × total_objects`, prefixed `~` and rounded to 3 significant figures; on a full scan the
column is dropped and `Sampled` is renamed `Objects`, since nothing is estimated. `(untagged)` is a
type row like any other, always sorted last. **Truncation, both levels visible:** >5 sub-types ⇒ top
5 + `… N more sub-types`; >25 rows ⇒ whole types only, then `… N more types`.

**Takeaway** — corpus size, then the mix, with the estimate flagged: *"33,900 objects in the bucket;
from a 10,000-object sample, `article` leads at 66.3% (±1.0pp) and 2 of 7 types cover 90%."*
**Zero state:** zeroed tiles plus "no objects under {prefix}", and no chart or table.

### `es-template` — Index definition

*`es-indexes.md` read 1 · always `period: full`.* No chart. A two-column property table in this order:

`Template name` · `Index patterns` (comma-joined) · `Priority` · `Dynamic mapping`
(`strict`/`true`/`false`) · `Inline fields` (count of `template.mappings.properties`) ·
`Composed of` (`N component templates` — count only) · `Lifecycle policy` (or `none`) ·
`parse_origination_date` · `Write alias` (or `—`).

Zero `composed_of` ⇒ that row reads `inline mappings — no component templates`, and `Inline fields`
carries the real mapping size.

**Takeaway:** *"`dynamic: strict`, 15 component templates, ILM `type_agnostic-primary-lifecycle` with
origination-date parsing on."*
**Empty state:** template not found ⇒ render the `1b. Resolve` counts and say which case it is —
exists but isn't a template, versus absent in this env.

### `es-layout` — Partitioning & lifecycle

*`es-indexes.md` reads 2–3, off one shared `_cat/indices` payload · counts period-scoped, strategy
and phase definitions structural.* How the index is split *and* how it ages are the same question, so
one section — the only one allowed two tables.

**Tiles:** Strategy (`monthly`/`yearly`/`none`, sub-line = suffix format) · Partitions in window
(`of N all-time`, span `first → last`) · Total size GB (`M docs`) · Lifecycle (policy or `none`,
`N phases · M unmanaged`).

**Chart:** one 100%-wide stacked bar of byte share across phase/tier buckets, segments in size order,
each labelled with its %.

**Table A — lifecycle**, one row per bucket, size desc:

| Phase / tier | `min_age` | Actions | Indices | Docs | Size (GB) | % Vol |
|---|---|---|---|---|---|---|

Managed indices bucket by **ILM phase**; unmanaged ones as `tier:<data-tier>` with `min_age` and
`Actions` as `—`. A policy phase holding no index still gets a row, at 0.

**Table B — partitioning**; the third column is what makes the inference auditable:

| Property | Value | Evidence |
|---|---|---|
| Strategy | | live index-name suffixes |
| First / Last partition | | |
| Partitions (window / all-time) | | `_cat/indices` on `{IDX}-*` |
| Primary shards · Total shards · Replica factor | | summed `pri`, `pri × (1+rep)`, derived |
| Avg docs / partition · Avg size / partition (GB) | | derived |
| Undated proxy index | name, or `—` | `docs.count == 0` alongside dated children |

**Takeaway** — one sentence spanning both, and it states the strategy *with* its evidence, never
without: *"Monthly partitioning — 47 dated children spanning 2021.01 → 2026.08 — with 84.2% of bytes
still in `hot`; warm starts at 31d."*
**Degraded state:** `_ilm/explain` 403 ⇒ bucket Table A by tier only, said in a line above it.

### `es-volume-by-year` — Volume share by year

*`es-indexes.md` read 4 · period-scoped. The headline insight of the ES layer.*

**Chart:** one column per calendar year, **ascending left to right**, plotting **% of total volume**,
each labelled with its percentage; absolute GB in the tooltip, not the axis. Never sort by size —
chronological order is what makes a growth or backfill shape legible.

**Table** — one row per year, ascending:

| Year | Partitions | Docs | Size (GB) | % Vol | Cumulative % | YoY Δ |
|---|---|---|---|---|---|---|

`YoY Δ` is the signed size change against the previous row, `—` on the first.

- **Base** — share of the **in-window** total, so the column sums to 100%; when the period isn't
  `all`, also state the window's share of all-time. Leave a 99.9%/100.1% column alone.
- **Gaps are signal** — a year inside the span with no partitions renders as an explicit 0% row.
- **`unknown`-year rows** (the undated proxy) are excluded from the base and named as excluded
  beneath the table, never folded into a real year.

**Takeaway (concentration line):** *"2024 is the largest year at 31.2%; 3 of 11 years hold 80% of the
volume."*

### `xlayer-reconcile` — S3 ↔ ES reconciliation

*Offerable only when both scopes ran · carries both scope badges.*

**Tiles:** S3 objects in bucket (exact) · ES docs in window · Delta (`ES − S3`, signed, sub-line
`×N.N ratio`). Always the **exact** S3 total, never the sampled count — a sample-vs-corpus delta is
meaningless.

**Table:** one row per layer — `S3 | bucket/prefix | objects | full bucket` and
`ES | {IDX}-* | docs | window`.

**Standing note:** the counts are **not** expected to match — S3 holds one object per document; ES
spans partitions, replicas, and other sources, and its side is period-scoped while S3's is not. The
delta is context, never a defect.

## 4. Agent data hand-off

Subagents return **data, not prose** — one fenced ```json block per requested section, **one block per
section even when it merges two records**, carrying raw counts so the main thread computes nothing it
wasn't given. Field names are the column names above; keep them in step when either changes.

```json
{"section": "s3-artifacts",
 "rows": [{"document_type": "article", "sampled": 275, "pct": 66.3,
           "sub_types": [{"document_sub_type": "news", "sampled": 170, "pct_of_type": 61.8, "pct": 41.0}]}],
 "total_objects": 33900, "sampled": 415, "sample_pct": 1.2, "tag_reads_failed": 0}
{"section": "es-layout",
 "buckets": [{"bucket": "hot", "min_age": "0ms", "actions": "rollover,set_priority",
              "indices": 12, "docs": 812000, "bytes": 38843105280, "pct": 84.2}],
 "partitioning": {"strategy": "monthly", "suffix": "YYYY.MM.01", "first": "…-2021.01.01",
                  "last": "…-2026.08.01", "partitions_window": 47, "partitions_all": 68,
                  "pri": 47, "shards_total": 94, "proxy_index": "type_agnostic-primary",
                  "parse_origination_date": true},
 "policy": "type_agnostic-primary-lifecycle", "phases": 3, "managed": 47, "unmanaged": 0,
 "total_bytes": 46114626765, "total_docs": 964000}
{"section": "es-volume-by-year",
 "rows": [{"year": "2024", "partitions": 12, "docs": 70110, "bytes": 14384218112, "pct": 31.2, "cumulative_pct": 49.6}],
 "total_bytes": 46114626765, "total_bytes_all_time": 46114626765,
 "excluded": [{"index": "type_agnostic-primary", "reason": "undated proxy/base", "docs": 0}]}
```

`es-layout` is the shape to get right: `buckets` (one per ILM phase or `tier:*`, unmanaged ones with
`min_age`/`actions` null) and `partitioning` (flat properties) are **two records in one block** —
never two blocks, never merged into one array. `es-template` and `xlayer-reconcile` are flat
key/value blocks needing no example. `bytes` is always raw bytes; the artifact converts to GB.

Plus one `meta`: `{"env": …, "index": …, "sample": "10000", "period": "3m",
"window": "2026-05-15→2026-08-15", "scanned_at": "<ISO>", "transport": …}` — `sample` on S3 runs,
`period`/`window` on ES runs. A section that couldn't be fetched returns
`{"section": …, "error": "<verbatim one-liner>"}` and renders with that error, never dropped. Prose
back from an agent is used as-is for that section's table rather than re-running, and the degradation
is noted in chat. Never request `s3-totals`, `s3-type-mix`, `s3-subtype-matrix`, `es-components`,
`es-ilm`, or `es-partitioning` — none exist.

Close the artifact with **one** summary sentence per scope: *"`type_agnostic-primary` @ staging —
monthly-partitioned, hot→warm ILM at 31d, 46.1 GB with 2024 the largest year."*
