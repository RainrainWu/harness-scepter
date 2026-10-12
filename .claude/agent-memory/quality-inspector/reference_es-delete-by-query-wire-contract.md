---
name: es-delete-by-query-wire-contract
description: Verified Elasticsearch _delete_by_query wire facts — timeout is NOT an overall deadline, conflicts=proceed leaves the doc undeleted, response keys are unconditional, failures use cause (bulk) vs reason (search), and routing is copied automatically. Load when reviewing any delete-by-query / update-by-query / reindex code.
metadata:
  type: reference
  repo: search-infra-connector
---

# `_delete_by_query` wire contract (ES 8.15 source + the pinned client)

Each cost several verification hops; none is derivable from our code.

- **`timeout` is per-sub-request, not a total budget** — "the period each deletion request waits
  for active shards". There is **no overall server-side deadline** for
  `wait_for_completion=True`. So "set `timeout=Ns` and `request_timeout=N+30` so ES gives up
  first" is **inverted**: ES outlives the transport deadline, the client raises
  `ConnectionTimeout`, and the ES task keeps deleting. Bound the search phase with
  `search_timeout`, cap work with `max_docs`, or poll the task instead.
- **`conflicts="proceed"` skips the conflicting document; it is not a retry.** ES snapshots the
  index and deletes by internal version, so a doc changed since the snapshot **survives** and is
  counted in `version_conflicts` — it is *not* in `failures[]`. Treating `version_conflicts > 0`
  as warning-only therefore leaves surviving docs behind. Default `conflicts="abort"` surfaces
  the same event in `failures[]` instead.
- **Every field a guard reads is written unconditionally.** `BulkByScrollResponse.toXContent`
  always emits `took`, `timed_out` and `failures` (even empty); `Status.innerXContent` always
  emits `total`, `deleted`, `batches`, `version_conflicts`, `noops`, `retries`, `throttled*`,
  `requests_per_second`. So those keys cannot `KeyError` under `wait_for_completion=True`, and
  `deleted + version_conflicts == total` is the crispest "nothing survived" invariant.
- **`total` is matched hits, not a sum** — it comes from the scroll's `getTotalHits()`, counting
  every doc matched at snapshot time including ones a bulk failure aborted. So
  `total == deleted + version_conflicts` holds *only on a clean run*. A test factory computing
  `total` as that sum while also injecting `failures[]` builds a shape ES never emits.
- **`timed_out` is near-inert unless `search_timeout` is set** — it propagates
  `searchResponse.isTimedOut()`, effectively always `false` by default.
- **Two failure shapes, both real.** Search-phase entries nest the exception under `reason`;
  bulk-phase entries nest it under `cause`. Both inner objects come from
  `generateThrowableXContent`, so `type`/`reason` are the right inner keys for both, and
  `failure.get("cause") or failure.get("reason")` is correct.
- **Routing is copied for free** — `buildBulk` runs `copyMetadata(...)` → `setRouting(...)`. This
  matters because hand-rolled `bulk` delete actions of shape `{_op_type, _index, _id}` carry
  **no routing**, so on the routed tenant scheme those deletes went to the wrong shard. Moving to
  delete-by-query silently fixes that; nothing tests it.
- **Privileges:** the search phase needs index `read`, the delete phase index `delete`
  (`indices:data/write/delete*` covers `/byquery`). The ingestor roles in `terraform/es_roles.tf`
  already carry both, so a bulk→DBQ swap needs no role change.

See [[search-infra-connector-inspection-guide]] for the surrounding repo constraints.
