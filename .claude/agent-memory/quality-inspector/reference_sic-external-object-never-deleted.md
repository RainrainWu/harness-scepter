---
name: sic-external-object-never-deleted
description: search-infra-connector reads, writes and tags an external `ingest_object` S3 object in place but never deletes it — the s3:DeleteObject grant and the "full object lifecycle" prose over-claim the last verb. Check before accepting any in-place-lifecycle description.
metadata:
  type: reference
  repo: search-infra-connector
---

# The `ingest_object` external object is never deleted

`s3:DeleteObject` in the `additionalIngestionSourceAccess` statement
(`terraform/document_ingestion_infra/aws_iam.tf`) is an **unexercised grant** on external
buckets, and the comment above it — "processed in place (read, inferred, written back, tagged,
deleted), so the grant covers the full object lifecycle" — over-claims the last verb.

The derivation (re-check it, don't trust this note alone):

- `__resolve_ingest_obj_type_agnostic` (`src/externals/s3.py`) honours the pointer, so
  `get_object` / `put_object` / `put_object_tagging` genuinely do target the external object.
  The in-place claim is true for read/write/tag.
- The only S3 object delete on the type-agnostic path is `del_type_agnostic_documents`, called
  from exactly one place: `delete_typed_documents` (`src/use_cases/ingestion.py`), which builds a
  **fresh pointer-free** `IngestSource` → always the default bucket. `EventIngestionTypedDoc`
  never carries a source pointer at all.
- The type-agnostic DELETE path (`delete_type_agnostic_documents`) does **no** S3 delete — it
  `head`s the canonical location via `head_type_agnostic_document` (which hardcodes
  `__resolve_default_bucket_by_scheme` + `type_agnostic/{scheme}/{uuid}.gzip`) and then deletes
  from ES only.

**Why it matters:** an operator reading the lifecycle prose expects their source object to be
cleaned up, and it will not be; and the grant is wider than the code needs. Same shape as the
silent-write family in [[search-infra-connector-inspection-guide]], inverted — here the
*documentation* claims a write that never happens.

**How to apply:** whenever a diff (docs or Terraform) describes the external-source object
lifecycle, verify each verb against a caller trace, not against the neighbouring comment — the
inaccurate comment predates and seeds the copies.
