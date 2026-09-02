# Layout — chat line, then the artifact

**Publish the artifact every run** — the chat line summarises it, never replaces it.

## The chat line

One line, plus a second only when the verdict isn't `HEALTHY`:

```
🟢 HEALTHY — 208,740 chunks, all embedded · production/primary
   (duplicate check unverified — 208,740 chunks > 40,000 precision ceiling)

🔴 BROKEN — 12 missing chunk indices (40,219 of 40,231) · staging/primary
Re-index; a partial delete or interrupted bulk is the usual cause. Detail: <link>
```

One sentence per takeaway, **each number appearing exactly once**, framed as "does it work". Don't
restate what the artifact shows. `INDETERMINATE` names what couldn't be read and which verdicts stay
open — never rounded down to the optimistic one.

## The artifact

Load `artifact-design` first. Four sections **in ladder order**, so scanning the page walks the path the verdict took.

**1 — Verdict hero.** Verdict, reason string, any qualifier, and the resolved scope
(env · scheme · identifier · scanned-at). Renders the ladder as a checklist — each rung pass / fail /
not-reached — so a reader sees *why* rung 4 fired and that 5–7 were never evaluated. That is what
makes the determinism legible rather than merely claimed.

**2 — S3 object.** Existence, key, size (marking the huge-consumer threshold when crossed),
content timestamp, last-modified, storage class, tags. When absent, state the exact key searched
rather than rendering an empty table.

**3 — Elasticsearch.** *Searchable*: alias reachability and the concrete indices. *Intact*: counts
with derived checks as pass/fail beside the raw numbers, and the cardinality precision threshold
beside `distinct_idx` — a duplicate finding can't be judged without it. A chunk-index gap is worth
drawing rather than tabulating; load `artifact-diagramming` first, and skip it when there are none,
since a solid bar carries no information.

**4 — Recent logs.** Timeline, newest first, severity-coloured, header stating the window. When
empty, render `no log lines in the <window> window` **plus a note that ingestion log retention is far
shorter than the index** — without it an empty section reads as a clean bill of health.

## Remedies — name them, never do them

| Verdict | Remedy |
|---|---|
| `NOT INGESTED` | Submit it; confirm the producer targeted this env and scheme |
| `ORPHANED` | Delete the indexed chunks, or restore the source if unintended |
| `MISSING` | Re-enqueue; check the logs section and the DLQ first |
| `BROKEN` (gaps/dupes) | Re-index — a partial delete or interrupted bulk is the usual cause |
| `BROKEN` (alias) | Fix the alias wiring; the data is fine, the routing isn't |
| `STALE` | Re-ingest to pick up the newer source |
| `PARTIAL` | Re-run inference for the unembedded chunks |

Deleting a >10k-chunk document has its own trap: a delete path reading with `search(size=10000)`
removes only the first 10,000 and orphans the tail. Say so whenever a remedy involves deletion.

## Degraded sections, favicon and title

A section returning `error` renders in place with its error text and the rungs it made
`INDETERMINATE` — never omitted, since a missing section is indistinguishable from one with nothing
to report. Favicon `🔎`, stable across redeploys. Title a short noun phrase naming the document —
`Doc 3f2a1b4c — staging`. Re-inspecting the same document in the same env redeploys to the same file
path; a different document is a different artifact.
