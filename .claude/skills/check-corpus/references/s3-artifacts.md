# S3 artifacts — fetch reference

How the ingestion bucket is counted. **Fetching only** — presentation lives in
[visualisation.md](visualisation.md). Feeds the single `s3-artifacts` section, plus `xlayer-reconcile`
when the ES scope also ran. `scripts/scan-s3-artifacts.sh` owns env→bucket/role selection, listing,
sampling, tagging, and aggregation — run it rather than reassembling the calls.

```bash
bash .claude/skills/check-corpus/scripts/scan-s3-artifacts.sh --env <staging|production> \
  [--sample <1000|10000|100000|all>] [--prefix <key-prefix>] [--progress-file <path>]
```

Literal args only — no `${VAR}` / `$(…)` in the outer command. `--sample` defaults to `10000`.

**No `--period`.** This layer is scoped by **sample size, not time window**: cost is one tagging call
per sampled object, so a sample bounds the run where a window can't — and `LastModified` is ingest
time, never publication date.

**Progress** — `progress\t…` to **stderr** on listing, on sample selection, **every 1,000 tagged
objects** (`tagged 4000/10000`), and on completion; `--progress-file` appends the same as
`HH:MM:SS\ts3\t<message>`. Always pass one — it's the only way the main session sees a backgrounded
run advance, and it never touches stdout, so the blocks stay clean.

## Config, where the type lives, how the sample is drawn

| env | bucket | AWS role |
|---|---|---|
| staging | `elasticsearch-ingestion-staging` | `power-access` |
| production | `elasticsearch-ingestion-prod` | `ddep-team-chat-retrieval` |

Objects are flat under `type_agnostic/primary/{document_uuid}.gzip` — the key encodes **no** type.
`document_type` and `document_sub_type` are S3 **object tags** set via `put_object_tagging` (see
`search-infra-connector/src/externals/s3.py`); other tags are ignored, and an empty `TagSet` counts as
`(untagged)/(untagged)`. Object content is never downloaded — `get-object-tagging` reads tags only.

Sampling is **systematic, not first-N**: list every key, then take every *k*-th, `k = total/N`.
First-N is the lexicographic head of a UUID space, which correlates with whatever wrote those UUIDs
first; systematic costs the same listing and survives any ordering. `--sample all` tags everything.
The listing is complete and cheap (paginated, no per-object call), so `total_objects` is **exact at
every sample size** — only the type breakdown is estimated.

## Output sections

| Section | Rows |
|---|---|
| `0. Scope` | env, bucket, prefix, `sample_requested`, `sampling`, scanned_at |
| `1. Totals` | `total_objects` (exact), `sampled`, `sample_pct` |
| `2. Tag breakdown (of sample)` | `count \t document_type \t document_sub_type`, count-desc |
| `3. Reconciliation` | `tag_reads_ok`, `tag_reads_failed` |

- **Section 2 counts are sample counts, not corpus counts.** The percentages are what carries over;
  absolute counts scale only as `pct × total_objects` and must be labelled estimates.
- **`tag_reads_failed` = `sampled − tag_reads_ok`.** Failed reads produce no row, so they'd vanish
  silently while shrinking the denominator every percentage uses. Surface as "N tag reads failed
  (excluded from percentages)" — never as `(untagged)`, which means the object read fine and has no tag.

## Cost and failure modes

One `get-object-tagging` call per **sampled** object, serially, in a single `nine aws exec`: 1k ≈
seconds, 10k the default balance, 100k and `all` long runs (warned on stderr above 50k). A slow run
wants a smaller tier, never a time window.

- **`invalid --env` / `invalid --sample` (exit 2)** — scoping miss; re-ask rather than guessing.
- **Listing returns nothing** — bucket empty or prefix wrong; `total_objects = 0`, and section 2
  emits `EMPTY — no objects under <prefix>`. Render the zero state and stop; **never silently retry
  the other env.**
