# Verdict — the deterministic ladder

Seven states. **Ordered ladder, first match wins, no scoring** — two runs over the same data must
produce the same verdict. It reports the **earliest** stage that broke, not the loudest symptom.

Each non-`HEALTHY` verdict carries exactly one reason, from this fixed set so it stays diffable
across runs. Where several `BROKEN` reasons apply, report them all — they diagnose different faults.

| # | Verdict | Condition | Reason string |
|---|---|---|---|
| 1 | ⚫ `NOT INGESTED` | `s3.exists == false` **and** `chunk_count == 0` | `never submitted` |
| 2 | 🔴 `ORPHANED` | `s3.exists == false` **and** `chunk_count > 0` | `source object deleted, N chunks still indexed` |
| 3 | 🔴 `MISSING` | `s3.exists == true` **and** `chunk_count == 0` | `source object present, nothing indexed` |
| 4 | 🔴 `BROKEN` | any **exact** integrity check fails — below | `not reachable via alias` · `N duplicate chunk indices` · `N missing chunk indices` · `unexpected index base` · `missing attribution: <fields>` |
| 5 | 🟡 `STALE` | `s3.content_timestamp > es.content_timestamp` | `source content is <duration> newer than the indexed content` |
| 6 | 🟡 `PARTIAL` | `embedded_count < chunk_count` | `N of M chunks carry no embedding` |
| 7 | 🟢 `HEALTHY` | everything above passed | — |

Two strings are appended rather than being verdicts of their own: `<section> unreadable: <one-liner>`
for `INDETERMINATE`, and `duplicate check unverified (<n> chunks > 40,000 precision ceiling)`.

Logs never appear in the ladder — they explain a verdict, never set one, or the same document would
change verdict as logs age out of retention.

## Rung 4 — only exact checks may fire it

`cardinality` is an estimate above 40,000 ([elasticsearch.md](elasticsearch.md)), so comparing it to
an exact count invents duplicates on exactly the documents this skill is for — a real inspection saw
208,509 against a true 208,740 and would have said `BROKEN` for nothing.

| Check | Fires when |
|---|---|
| alias | `reachable_via_alias == false` |
| attribution | `attribution.missing` non-empty |
| index base | `min_idx != 0` — invalidates the span arithmetic, so report rather than compute through it |
| **span** | `chunk_count != max_idx - min_idx + 1` — more values than slots ⇒ duplicates certain; fewer ⇒ gaps certain |
| duplicates | `distinct_idx != chunk_count`, **only when `cardinality_exact`** |

Span is the workhorse: `value_count`, `min` and `max` are exact, so pigeonhole catches real
corruption without cardinality at all.

**Span passing while `cardinality_exact` is false** ⇒ rung 4 passes, the ladder continues, and the
verdict carries `duplicate check unverified (<n> chunks > 40,000 precision ceiling)`. What stays
unproven is narrow: an exactly-cancelling set of duplicates and gaps. Blocking would bury a certain
finding behind a hypothetical one.

## Rung 5 — compare content, never object metadata

**`s3.last_modified` is not a staleness signal.** The pipeline rewrites the object itself — the
write-back preserving embeddings refreshes it — so it moves when the *pipeline* runs, not when the
*source* changes, marking every processed document permanently stale. A real inspection called a
healthy document `STALE` this way.

Compare the document's own `@timestamp` on both sides: the S3 tag against the chunks. It moves only
when the document genuinely is a newer version.

## INDETERMINATE

**Reserved for an unreadable section**, not a sub-check that can't be proven. Every rung reading an
errored section is `INDETERMINATE` — unless an **earlier** rung already matched on data that was
available, since the ladder is ordered. Name which verdicts remain possible, so the reader knows the
size of the gap: *"S3 unreadable — cannot distinguish HEALTHY from ORPHANED or STALE"*.

**Anti-patterns:** no composite scoring, no verdict from the agent, no "probably fine", no inferred
expected chunk count — there is no external number to compare against.
