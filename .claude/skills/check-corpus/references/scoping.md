# Scoping — resolve the run before fetching anything

**env**, **layer**, and then the layer's own scope — **sample size** for S3, **period** + **index**
for ES — decide the whole run. Settle them before spawning any agent. Never guess an env, and never
run two envs in one go.

**The two layers are scoped differently on purpose.** S3 is bounded by *how many objects to tag*
(cost is one API call each); ES is bounded by *which partitions to read* (cost is flat). Don't offer
a period for S3 or a sample size for ES.

## 1. Pre-parse `$ARGUMENTS`

Lowercase, take whatever is already answered, ask only for the rest.

| Token | Sets |
|---|---|
| `staging` · `prod` / `production` | env |
| `s3` · `artifact(s)` · `bucket` | layer includes S3 artifacts |
| `index` · `ilm` · `template` · `partition` | layer includes ES indexes |
| `1k` · `10k` · `100k` · `every object` | S3 sample size |
| `last month` · `last quarter` · `last year` · `last 5 years` | ES period |
| `all` / `full` | both — `sample=all` and `period=all` |
| `primary` · `primary_private` · `primary_tenant` (or a full `type_agnostic-*` name) | scheme (implies the ES layer) |

## 2. Ask what's left

`AskUserQuestion` caps at **4 questions per call, 4 options each**. Drop any already answered.
**Layer comes first and alone-ish**, because it decides which scope questions exist at all.

**Call 1 — Layer** (`multiSelect`) **+ Env:**

- **Layer** — `S3 artifacts` (object count + type breakdown in the ingestion bucket) ·
  `ES indexes` (template, partitioning + lifecycle, volume by year)
- **Env** — `staging` · `production`

**Call 2 — the scope questions the chosen layers imply** (at most four, so one call always fits):

- **Sample** (S3 only) — `10,000 (Recommended)` · `1,000 — quick` · `100,000 — thorough` ·
  `Every object`. Passed as `sample=1000|10000|100000|all`.
- **Period** (ES only) — `Full period (Recommended)` · `Last year` · `Last quarter` · `Last month`.
  The auto-added **Other** carries "last 5 years" or a range like `2024-01-01→2024-06-30`.
- **Scheme** (ES only) — `primary` (main public) · `primary_private` · `primary_tenant`
- **Sections** (ES only, `multiSelect`) — `Everything (Recommended)` plus the ES ids from
  [visualisation.md §3](visualisation.md#3-sections--exact-content): `es-template`, `es-layout`,
  `es-volume-by-year`. S3 is a single section, so it has nothing to pick.

Nothing selected for Layer ⇒ `Nothing to check.` and stop. Nothing for Sections ⇒ render every
section for the chosen layer(s).

**Sample size is a cost dial, and the tiers are roughly**: 1k ≈ seconds and ±3pp on a headline
share · 10k ≈ ±1pp · 100k ≈ ±0.3pp · `all` exact but long. Recommend 10,000 unless the user asks for
precision; the object **total is exact at every tier** — only the type mix is estimated.

**Scheme → index** — `type_agnostic-<scheme>`, passed to the agent as `index=`. `type_agnostic` is
the only supported collection: fixed, not asked (a one-option question is noise, and the tool needs
two). Another collection is out of scope — say so rather than attempting it. The three schemes need
not share a shape — partitioning, mapping style, and ILM attachment can differ — so report what comes
back. `EMPTY` with zero indices/aliases ⇒ that scheme doesn't exist in that env; say so, and **never
silently retry another env or scheme**.

## 3. Sample → S3 scope

| Option | Pass as | Cost |
|---|---|---|
| 1,000 | `sample=1000` | seconds, ±~3pp |
| 10,000 (default) | `sample=10000` | ±~1pp |
| 100,000 | `sample=100000` | long, ±~0.3pp |
| Every object | `sample=all` | exact, longest |

The script draws the sample **systematically** — every *k*-th key, not the first N — and always lists
the full bucket, so `total_objects` is exact regardless of tier. Say the sample size and its
implied precision in the artifact header; a reader can't infer either.

## 4. Period → ES bounds

Windows **trail from now**, not calendar-aligned — "last quarter" is the last 3 months, not the
previous fiscal quarter. Upper bound is always now. The resolved window goes in the artifact header.

| Option | Lower bound | Pass as |
|---|---|---|
| Last month | `date -v-1m +%Y-%m-%d` | `period=1m` |
| Last quarter | `date -v-3m +%Y-%m-%d` | `period=3m` |
| Last year | `date -v-12m +%Y-%m-%d` | `period=12m` |
| Last 5 years | `date -v-60m +%Y-%m-%d` | `period=60m` |
| Full period | none | `period=all` |

An explicit range passes as `period=FROM:TO`, ISO and **colon**-separated (`2024-01-01:2024-06-30`) —
that's what the script parses; render it with an arrow in the header if you like. ES filters
partitions by their suffix date (`YYYY.MM.01` / `YYYY-MM` / `YYYY`), in-window if the month overlaps
at all.

**Only the ES count sections are period-scoped**: `es-volume-by-year` and both `es-layout` tables.
`es-template` and the ILM policy's own phases are structural — mark them `period: full` rather than
leaving it ambiguous. `s3-artifacts` carries `sample: N` instead, and `xlayer-reconcile` carries both.

## 5. Edge cases

- **Empty bucket or window** — render the section with "no objects under {prefix}" / "no data in
  {window}". Never widen automatically; offer it as a follow-up.
- **Sample larger than the bucket** — the script tags everything and reports `sampled = total`; say
  "full scan" rather than claiming a sample.
- **Period narrower than one partition** — ES partitions are monthly at finest, so a sub-month window
  still resolves to one. Note the granularity floor rather than implying daily precision.
- **`sample=all` on a large bucket** — one tagging call per object. Warn before spawning when the
  total exceeds ~50k and offer a smaller tier, rather than grinding.
