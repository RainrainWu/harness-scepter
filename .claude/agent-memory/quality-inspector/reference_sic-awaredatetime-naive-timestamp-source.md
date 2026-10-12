---
name: sic-awaredatetime-naive-timestamp-source
description: Tightening a pydantic type on a search-infra-connector document field is a silent-delete risk, not test fallout — the read path raises PermanentIngestionError so the SQS message is deleted with no redrive, and a write-path-only fix never covers already-stored data.
metadata:
  type: reference
  repo: search-infra-connector
---

# Tightening a pydantic constraint on a document field (RTV-1278 pattern)

The case that established this: `DocumentMetadataCommon.timestamp` went from bare `datetime` to
`AwareDatetime`, while the value is forwarded verbatim by `to_type_agnostic_doc.py`'s adaptors
from `document-extraction`'s `PrivateDBDocument.from_nine_docs_api_response`, whose own contract
fixture uses a **naive** ISO string. So the tightening was reachable from real upstream data.

**Why it is dangerous rather than noisy.** On the read path
(`S3GatewayV2.__get_type_agnostic_document`, `aggregate_type_agnostic_document`) a
`pydantic.ValidationError` becomes `ArtifactValidationError` → `PermanentIngestionError` → the
SQS message is **deleted with no redrive** ([[search-infra-connector-permanent-error-classification]]).
On the write path the same error is not a repo-defined exception, so it falls to `entrypoint.py`'s
bare `except Exception` and redrives to the DLQ — noisy, but recoverable. Same root cause, two
completely different blast radii.

**How to apply.** For any PR tightening a constraint on a type populated by an adaptor from a
producer repo:
1. Trace the upstream contract, including the *producer's own test fixtures* — a naive/loose
   fixture is strong evidence the real contract doesn't guarantee the tightened shape.
2. Reject a write-path-only fix. It is safe for documents created after the deploy, not safe.
   Name `__get_type_agnostic_document` and `aggregate_type_agnostic_document` explicitly — both
   read previously-stored bytes that no write-path coercion can reach.
3. The correct shape is a `@field_validator(mode="before")` on the base class, which covers
   `model_validate` and `model_validate_json`, every subclass and every call site at once. That is
   what landed and is on `main` today (`coerce_naive_timestamp_to_utc`).
4. Confirm the fix by **executing** it, not by inspection — round 2 of this exact PR was accepted
   on inspection and was wrong.
