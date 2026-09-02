---
name: inspect-doc
description: Inspect the end-to-end ingestion status of ONE document in one environment — the S3 source object, whether it is searchable and intact in the Elasticsearch index, and any recent ingestion logs mentioning it — then reduce all of it to a single deterministic verdict (HEALTHY / STALE / PARTIAL / BROKEN / MISSING / ORPHANED / NOT INGESTED). Asks for environment, scheme and the document identifier up front. Delegates every read to the read-only ingestion-inspector subagent, run in the background, and renders the detail as an HTML artifact with the verdict line in chat. Triggers when the user runs /inspect-doc, or asks things like "why isn't this document searchable", "is this doc indexed", "check the ingestion status of this uuid", "did this document make it into the index", "how many chunks does this document have", "this document is missing from search", "trace this document through ingestion", "is this doc stale".
---

# Inspect Document

One document, one environment, one scheme → **one verdict** plus the evidence behind it. The
per-document counterpart to `/ingestion-health` (pipeline-wide) and `/check-corpus` (corpus-wide).

**Read-only, always.** No re-ingestion, re-indexing, tag writes or queue redrives. If the verdict
implies a fix, name the fix and stop.

## Flow

1. **Scope** — env, scheme, identifier. All three required, none guessable. [`scoping.md`](references/scoping.md)
2. **Fetch** — one read-only `ingestion-inspector`, **`run_in_background: true`**. [`queries.md`](references/queries.md) · [`elasticsearch.md`](references/elasticsearch.md)
3. **Judge** — apply the ladder to the returned blocks. [`verdict.md`](references/verdict.md)
4. **Render** — verdict in chat, **and publish the artifact**. [`layout.md`](references/layout.md)

**Step 2 never blocks.** A large document's scroll and a wide log window are each slow enough to
strand the session. Emit one line — `Kicked off the inspector for <uuid> in staging/primary — I'll
relay the verdict when it lands.` — then end the turn. Never poll, never read the agent's output file.

**One agent, not three.** S3, ES and logs are parallelised *inside* it, issued as one batch — fanning
out subagents would fragment `meta` and the ladder's inputs. A failed read returns its own `error`
block; the others still land.

**Step 4 always runs.** The artifact is the deliverable, not a flourish — a run that stops at the
chat line is unfinished. That holds when the verdict is `HEALTHY`, where "nothing to report" is the
temptation, and doubly when a section degraded, since the reader needs to see which rungs stood and
which could not be evaluated. Publish, then hand back the link.

## The rule that matters most

**Never count chunks with a search.** The 10,000-hit window silently caps a `search`, and the
documents this skill exists for are exactly the ones that exceed it — a 200,000-chunk document
reports 10,000 and every integrity check downstream then lies. Use `count` and aggregations only:
exact at any size, mechanics in [`elasticsearch.md`](references/elasticsearch.md).

## Verdict

Seven states, an **ordered ladder, first match wins** — reproducible rather than a judgement call, and
reporting the *earliest* stage that broke rather than the loudest symptom. A rung whose inputs are
missing degrades to `INDETERMINATE`, naming what remains possible; it is never assumed to pass.

| # | Verdict | Means |
|---|---|---|
| 1 | ⚫ `NOT INGESTED` | No S3 object, no ES chunks — never submitted |
| 2 | 🔴 `ORPHANED` | ES chunks exist, S3 object gone — deleted at source, still searchable |
| 3 | 🔴 `MISSING` | S3 object exists, zero ES chunks — submitted, never landed |
| 4 | 🔴 `BROKEN` | Gaps, duplicates, missing attribution, or unreachable via the alias |
| 5 | 🟡 `STALE` | Intact, but the source *content* is newer than what is indexed |
| 6 | 🟡 `PARTIAL` | Intact and current, some chunks unembedded — lexical, not semantic |
| 7 | 🟢 `HEALTHY` | All checks pass |

## Not findings

- **No recent logs.** Retention is far shorter than the index, so an older document has none by
  design. Render `no log lines in the <window> window`, never "no errors".
- **Non-unique `text_hash`.** Chunk dedup makes it expected; useless as a duplicate signal.
- **Chunk count vs page or word count.** Chunking is no fixed ratio; integrity is internal consistency.

Identifier and scheme edge cases — nothing found, ambiguous match, mis-prefixed object, scheme
absent in that env — are all in [`scoping.md`](references/scoping.md); an unreadable section is in
[`verdict.md`](references/verdict.md).
