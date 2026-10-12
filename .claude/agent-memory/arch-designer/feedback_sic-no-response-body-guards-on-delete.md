---
name: sic-no-response-body-guards-on-delete
description: On search-infra-connector ES delete paths Rain rejects guards that inspect a 200 response body (version_conflicts, failures[], timed_out) — orphan chunks are swept by periodic scanning, so the gateway only raises on transport/API exceptions
metadata:
  type: feedback
  repo: search-infra-connector
---

Do not add (or defend) partial-success guards that parse an ES `200` response body on the document
**delete** path. Raise only from `except (ApiError, TransportError)`. Over PR #387 (RTV-1319) the
`version_conflicts` guard was struck in review round two and the `failures[]` / `timed_out` guards in
round three, together with the private helpers built to support them
(`__check_delete_by_query_result`, `__group_delete_by_query_failures`) — and `conflicts="proceed"`
was kept, which is the same posture stated in the request itself.

**Why:** orphaned chunks left behind by a partial delete are cleaned up by regular scanning, so the
design pays nothing for tolerating them; a response-body guard buys a redrive that the sweep would
have handled anyway, and drags along extra exception kwargs and test surface. Simplicity of the
delete path beats exactness of its error reporting.

**Caveat on the stated reason:** there is no scheduled sweep that revisits deleted documents — the
only cron is the staging replication catch-up, and backfill enumerates *existing* S3 artifacts, so it
cannot reach a doc whose artifact is gone. Keep the preference; just don't repeat "a periodic scan
cleans it up" as fact.

**How to apply:** when proposing delete-path error handling here, default to exception-class-only
routing (see [[sic-error-classification-by-exception-class]]) and do not reintroduce response
inspection. Note the knock-on: the `error_types` / `reasons` kwargs on `DocumentDeletionError` exist
only to serve such a guard, so they go with it. The equivalent guard on the **bulk index** path
(`__group_bulk_errors`, `bulk index failures`) is untouched by this and stays — the preference is
specific to delete.
