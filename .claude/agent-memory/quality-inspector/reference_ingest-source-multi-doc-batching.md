---
name: ingest-source-multi-doc-batching
description: IngestSource.document_uuids can carry several documents per SQS message, so a per-doc loop that raises mid-loop starves every doc behind it on every redrive.
metadata:
  type: reference
  repo: search-infra-connector
---

`s3.py::get_type_agnostic_documents` iterates `ingest_source.document_uuids` (a list), so one `EventIngestionTypeAgnosticDoc` can legitimately bundle multiple documents.

A `for doc in docs: ... raise` in `use_cases/ingestion.py` therefore skips all work — including persistence and lexical indexing — for docs after the one that raised. Since SQS redelivers the whole message, the offending doc is hit first every time, permanently starving the rest until `maxReceiveCount` is exhausted and the *entire* batch lands in the DLQ, including docs that would have succeeded trivially.

**How to apply:** in any per-doc loop, check whether a raise or early exit sits inside the loop body. The safe shape is: attempt and persist every doc, accumulate which ones are incomplete, and raise once after the loop. `infer_type_agnostic_documents` follows this pattern today (`stuck_docs` accumulates, the raise is post-loop) — treat it as the reference implementation.
