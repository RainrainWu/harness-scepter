---
name: ingest-source-multi-doc-batching
description: IngestSource.document_uuids can carry multiple docs per SQS message/event — per-doc loops in use_cases/ingestion.py must not raise mid-loop before persisting/attempting all docs, or later docs in the batch are starved every redrive.
metadata:
  type: reference
  repo: search-infra-connector
---

`src/externals/s3.py::get_type_agnostic_documents` iterates `ingest_source.document_uuids` (a list) and returns a tuple of `TypeAgnosticDocument` — so a single `EventIngestionTypeAgnosticDoc` / SQS message can legitimately bundle more than one document. Any function in `src/use_cases/ingestion.py` that does `for doc in docs: ... raise SomeError(...)` on a per-doc condition will, on raising for doc N, skip all work (including `put_type_agnostic_documents` / lexical indexing) for docs N+1..end in that same message — and since SQS redelivers the whole message, doc N (whatever made it raise) will keep being hit first on every redrive, permanently starving the docs behind it until `maxReceiveCount` is exhausted and the *whole batch* — including docs that would have succeeded trivially — lands in the DLQ.

**How to apply:** When reviewing or writing per-doc loops in `ingestion.py` (or similar batch-processing use cases elsewhere), check whether a raise/early-exit sits inside the loop body. The safe pattern is to attempt/persist progress for every doc in the batch first, accumulate which docs are incomplete, and raise once *after* the loop (or not raise at all if using a redrive-safe partial-success signal) so no doc in the batch is starved by another doc's failure. Flagged this in DOCS-1156 (`infer_type_agnostic_documents`, `src/use_cases/ingestion.py`) — confirmed fixed in the round-2 review (2026-08-11): `incomplete_docs` accumulates across the loop, `put_type_agnostic_documents` runs for every doc, and the single `DocumentInferenceError` raises only after the loop. That round's related deadline-budget fix has its own gap — see [[search-infra-connector-inspection-guide]].
