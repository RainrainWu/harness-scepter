---
name: search-infra-connector-permanent-error-classification
description: entrypoint.py deletes the SQS message with no redrive on any PermanentIngestionError, including S3-tagging ClientErrors — relevant whenever a diff adds an S3-tagging write whose ticket rules out backfill.
metadata:
  type: reference
  repo: search-infra-connector
---

`entrypoint.py`'s dispatcher (line ~122) branches on exception type: `PermanentIngestionError` → log + **delete message** (no redrive); `TransientIngestionError` → **redrive**; bare `Exception` → **redrive** as uncategorised.

`ArtifactUploadError` and `ArtifactDownloadError` are both `PermanentIngestionError` subclasses, raised uniformly for every `ClientError` from any S3 call in `s3.py` — no distinction between a genuinely permanent cause (NoSuchKey, AccessDenied) and a transient one (throttling, network blip). Pre-existing and repo-wide; not a bug to flag on its own.

**Why it matters for review:** if a new feature stamps an S3 tag whose ticket has explicitly ruled out backfill, a transient S3 error during that tag write is swallowed as permanent — the document is already indexed and searchable so nobody notices, the message is deleted, and the metric loses that data point with no recovery path.

**How to apply:** for any new S3-tagging write path, check (1) which exception class it raises on `ClientError`, (2) whether that class is Permanent or Transient per the dispatcher, and (3) whether the ticket has ruled out backfill. If (2) is Permanent and (3) is true, flag the silent-data-loss risk as a Warning even though the exception choice is repo-conventional.

Note the converse trap too: a `SourceRecognitionError` is a `PermanentIngestionError`, but it is raised during *parsing* in `sqs.py` and re-raised out of the poll loop — so the delete-on-permanent handling never runs and the whole batch redrives to the DLQ instead. Permanent classification only takes effect if the error surfaces where the dispatcher can see it.
