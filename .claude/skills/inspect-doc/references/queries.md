# Queries — what the agent fetches, and the shape it returns

Three independent reads: **S3**, **Elasticsearch** ([elasticsearch.md](elasticsearch.md)), **logs**.

## Run them in parallel

**Issue all three in one batch — multiple tool calls in a single message.** None consumes another's
output, so serialising only lets the slowest gate the rest.

**Failure is isolated.** A read that fails returns its own `{"section": …, "error": …}` and the
others still land. Never abandon the batch — a partial answer still settles several rungs, and
[verdict.md](verdict.md) degrades the rest.

The agent returns **data, not prose**: one ```json block per section plus one `meta`. An agent that
returns a verdict has overstepped — the skill computes it, and the agent's is discarded.

## S3 — the source object

Head the object, don't download it; then read its tags.

Collect `exists`, `key`, `size_bytes`, `last_modified`, `etag`, `version_id`, `storage_class`, the
tag set, and the `@timestamp` tag surfaced separately as **`content_timestamp`** — rung 5 reads it.

```json
{"section": "s3", "exists": true, "key": "type_agnostic/primary/…",
 "size_bytes": 41234567, "last_modified": "2026-08-20T11:02:14Z",
 "etag": "…", "version_id": null, "storage_class": "STANDARD",
 "content_timestamp": "2026-04-09T10:52:29.495753",
 "tags": {"@timestamp": "2026-04-09T10:52:29.495753", "document_type": "transcript"},
 "huge": true}
```

`huge` is `size_bytes > 31457280` (30 MiB), the high-memory-consumer threshold — context, not a
verdict input. Absent ⇒ `{"section": "s3", "exists": false, "key": "<key searched>"}`; always echo
the key, since "not found" is only interpretable alongside where you looked.

## Logs — recent mentions

Filter the ingestion-consumer service to the `document_uuid` over the window; return matching lines
with timestamp and severity plus counts by severity. Cap at ~20 newest-first, setting
`truncated: true` and the total — a silently truncated section reads as a quiet document.

```json
{"section": "logs", "window": "24h", "total": 6, "truncated": false,
 "by_severity": {"error": 1, "info": 5},
 "lines": [{"ts": "…", "severity": "error", "body": "…"}]}
```

No matches ⇒ `total: 0`, rendered as *no log lines in the window*, never *no errors* — see
[SKILL.md § Not findings](../SKILL.md#not-findings).

## meta, and failure shape

```json
{"meta": {"env": "staging", "scheme": "primary", "identifier": "3f2a…",
 "identifier_form": "document_uuid", "scanned_at": "…", "degraded": []}}
```

`degraded` lists any section that fell back to a coarser read. An unfetchable one returns
`{"section": "<name>", "error": "<one-liner>"}` — never partial or invented data, never aborting the rest.

