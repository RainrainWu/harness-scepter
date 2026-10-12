---
name: search-infra-connector-permanent-error-classification
description: entrypoint.py deletes the SQS message with no redrive on any PermanentIngestionError (including every S3 ClientError), so exception class decides data loss — check it on new S3-tagging writes, on shared read helpers that must keep "not found" (Permanent) apart from "read failed" (Transient), and on errors raised where the dispatcher never sees them.
metadata:
  type: reference
  repo: search-infra-connector
---

`entrypoint.py`'s dispatcher (~line 127) branches on exception type: `PermanentIngestionError` → log + **delete message** (no redrive); other `IngestionError` (Transient) → **redrive**; bare `Exception` → **redrive** as uncategorised.

**S3 errors are uniformly Permanent.** `ArtifactUploadError`/`ArtifactDownloadError` are raised for every `ClientError` in `s3.py`, with no split between NoSuchKey/AccessDenied and throttling/network blips. Repo-wide and pre-existing — not a finding on its own. It becomes one when a new S3-tagging write's ticket rules out backfill: a transient error is then swallowed, the message deleted, and the data point lost with no recovery. For any new S3-tag write, check (1) the class raised on `ClientError`, (2) Permanent or Transient, (3) backfill ruled out — if Permanent and ruled out, flag a Warning.

**"Not found" and "the read failed" must never share a class (RTV-1238).** On `main`: zero hits after a complete read → `DocumentNotFoundError` (Permanent, raised by the caller's own empty-result check); an `ApiError`/`TransportError` or a partial-shard page in `__search_document_hits_page` → `DocumentRetrievalError` (Transient, redrives). An earlier revision raised the Permanent class for both, and because `__infer_with_chunk_reuse` catches `except DocumentNotFoundError: pass` as "not indexed yet, infer everything", real ES outages became silent full re-embeds with no log, Sentry or redrive. When a shared low-level helper wraps a library call and re-raises, check it doesn't hardcode one class across call sites with different retry semantics, and grep every `except <Class>` the raise can reach — trust the class hierarchy, not the name.

**Permanent only counts where the dispatcher sees it.** `SourceRecognitionError` is Permanent, but it is raised while *parsing* in `sqs.py` and re-raised out of the poll loop, so delete-on-permanent never runs and the whole batch redrives to the DLQ.
