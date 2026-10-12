---
name: progressive-inference-event-loop
description: In search-infra-connector each INFER write-back re-enqueues a continuation event that drives both the next inference round and the terminal INDEX pass; round sizing and termination; and why staging never infers non-test schemes locally.
metadata:
  type: reference
  repo: search-infra-connector
---

Verified on origin/main 2026-10-12 (after #421).

**One continuation drives two different next steps.** `infer_type_agnostic_documents`
(`use_cases/ingestion.py`) writes the partially-embedded doc back, tags `last_inferred_at` only once
embeddings are complete, then **unconditionally** calls
`msg_manipulator.populate_msgs(source_queue, (event_continuation,))`. That one message triggers the
next INFER round (embeddings incomplete) **or** the terminal INDEX pass (complete) — and INDEX is the
only place embeddings reach ES with `dual_indexing` and `semantically_searchable_since`. The INFER
path's own `index_document_type_agnostic(dual_indexing=False)` runs at the *start* of a round, so it
always lags one round behind. Any change that skips the continuation (even for a one-round doc) loses
the final embeddings. The INDEX path enqueues nothing, which terminates the chain. The ECS task role
has `sqs:SendMessage` on all four tiers.

Round size is `INFER_MAX_BATCHES_PER_ROUND` × the model's `invoke_batch_size` unique missing texts, or
`INFER_MAX_BATCH_SIZE_BYTES`, whichever binds. Progress is strictly monotonic (zero progress raises
the transient `DocumentInferenceError`), so chain length is self-bounding and needs no round counter.

**Staging skips local inference** when `ENVIRONMENT == "staging"`, the source is not external, and the
scheme is neither `is_test` nor `is_experiment`; it waits for prod's replicated `last_inferred_at` tag.
With bucket notifications gone, replicated objects reach INDEX only via the daily
`staging-replication-catchup.yml` (cron `37 20 * * *`, matrix `primary`, `primary_private`, 48h
`LastModified` lookback through `backfill-documents.yml`). To validate an inference change in staging,
use a test/experiment scheme.

See [[ingestion-schemes]], [[sic-artifact-scan-filter-semantics]].
