---
name: sic-not-found-vs-operation-failed-taxonomy
description: search-infra-connector ES gateway pattern (RTV-1238) — a shared scan/scroll helper must accept the caller's exception class rather than hardcoding one, because "zero hits" (Permanent, business-legitimate not-found) and "the read itself failed" (Transient, must redrive) are different failure modes that must not share one exception class.
metadata:
  type: reference
  repo: search-infra-connector
---

`ElasticsearchGatewayV2.__scan_document_hits` (`src/externals/elasticsearch.py`) wraps `elasticsearch.helpers.scan` and takes its exception class as a caller-supplied parameter (`error: type[DocumentRetrievalError] | type[DocumentDeletionError]`), rather than hardcoding one. This is deliberate and correct: the two things that can go wrong on a fetch are not the same thing —

- **Zero hits after a full, successful scroll** = genuine "document not found" = `DocumentSearchError` (`PermanentIngestionError`) — raised only by the caller's own `if not results: raise ...` check, never by the scan wrapper itself.
- **The scan/scroll itself raised `ApiError`/`TransportError`/`ScanError` mid-iteration** = a transient read failure = `DocumentRetrievalError` (`TransientIngestionError`, added specifically for this — there was previously no home for a transient *read* failure, so it fell through to `entrypoint.py`'s bare-`Exception` handler) — raised by the wrapper's `except` clause, one exception class per call site.

**Why it matters for review:** an earlier revision of this same diff had the scan wrapper raise `DocumentSearchError` (Permanent) for *both* cases. Since `__infer_with_chunk_reuse` catches `except DocumentSearchError: pass` to mean "not yet indexed, do full inference," that conflation silently swallowed real transient ES failures as "not indexed" — forcing a full silent re-embed with zero logging, zero Sentry capture, and no redrive, instead of the correct behavior (propagate untouched through `use_cases/ingestion.py`'s bare `except Exception: ...; raise` to `entrypoint.py`'s `except IngestionError` branch, which redrives). The fix was verified by tracing the exception's actual class hierarchy and every `except` site that could catch it — not by trusting the exception's *name*.

**How to apply:** whenever a shared low-level helper wraps a library call and re-raises, check whether the helper hardcodes one exception class across multiple call sites with different retry semantics. If "not found" and "operation failed" are being reported as the same exception type, that's a request to split them — verify by grepping every `except <ExceptionName>` site the wrapper's exception could reach, not just the one being touched.
