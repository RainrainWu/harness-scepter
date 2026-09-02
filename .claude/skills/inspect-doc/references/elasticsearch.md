# The Elasticsearch read

Every subtle trap in this skill lives here. Batched with the S3 and log reads — [queries.md](queries.md).

**Query the alias, not a concrete index.** Search traffic hits the alias, so reachability through it
*is* the searchability question — a document in a concrete index but absent from the alias is
`BROKEN`, and only an alias-scoped read detects it. The alias is **`type_agnostic-<scheme>-alias`**;
the bare `type_agnostic-<scheme>` is the index-name prefix and 404s as an alias, which would misread
as unreachable. Confirm against `_cat/aliases` rather than assuming either form.

## Counts — aggregations only, never a search

One request, filtered to the document, carrying:

| Agg | On | Gives |
|---|---|---|
| `value_count` | `chunk_idx` | `chunk_count` — exact at any size |
| `max` / `min` | `chunk_idx` | `max_idx` / `min_idx` — exact; confirm the base rather than assuming 0 |
| `cardinality` | `chunk_idx` | `distinct_idx` — **exact only below the ceiling**, see next |

**Elasticsearch caps `precision_threshold` at 40,000.** Below it, set the threshold above the chunk
count and `cardinality` is a true count. Above it, `cardinality` is an HLL estimate that typically
undercounts by a fraction of a percent — and comparing an estimate to an exact `chunk_count` invents
a duplicate finding on precisely the huge documents this skill exists for. A real inspection returned
208,509 against a true 208,740 and would have reported `BROKEN` for nothing.

So return **both** the threshold used and an explicit **`cardinality_exact: true|false`**
(`chunk_count <= precision_threshold`, threshold accepted). The skill will not infer it — a missing
value reads as `false`, disabling the duplicate check rather than guessing.

## Embeddings

Count chunks carrying an embedding versus total. **Test with an `exists` query on the vector field,
not by reading `_source`** — vectors are excluded from `_source` by default
(`exclude_source_vectors`), so `_source` reports every chunk as unembedded.

Read the field name from the live mapping; it differs between schemes.

## Freshness and attribution

**Freshness is content-to-content.** Return the document's own `@timestamp` from the chunks as
`content_timestamp`; rung 5 compares it to the S3 `@timestamp` tag.

Do **not** offer `last_ingested_at` as the other half: it records when a chunk was *written*, not
whether the index is behind the source, and an in-place update may not refresh it. Return it as
labelled context.

**Derive the required attribution set from the live mapping**, then check those. `missing` means
*required by the scheme and absent on this document* — never *"I looked for a field and didn't find
one"*. A real inspection listed `is_internal` and `is_private` as missing from a `primary` document;
neither exists in that scheme's mapping, and the false `BROKEN` would have stood.

```json
{"section": "es", "alias": "type_agnostic-primary-alias", "reachable_via_alias": true,
 "concrete_indices": ["type_agnostic-primary-2026.04.01"],
 "chunk_count": 208740, "distinct_idx": null, "max_idx": 208739, "min_idx": 0,
 "cardinality_precision_threshold": 40000, "cardinality_exact": false,
 "embedded_count": 208740, "embedding_field": "text_embedding",
 "content_timestamp": "2026-04-09T10:52:29.495Z",
 "last_ingested_at": "2026-08-22T11:23:53.312Z",
 "attribution": {"fields_checked": ["company_id", "is_public"], "missing": []}}
```

Zero chunks ⇒ `chunk_count: 0` with the other counts `null` — not an `error`. Absent is a finding,
not a failure to read.
