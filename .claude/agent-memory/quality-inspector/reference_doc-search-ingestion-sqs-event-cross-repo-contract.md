---
name: doc-search-ingestion-sqs-event-cross-repo-contract
description: How document-extraction's document-search-ingestion lambda's SQS publish maps onto search-infra-connector's consumer — body shape, the tenant vs public/private queue split, why private keys need no ingest_object, and the delete-then-publish ordering to check now that publishing is the only trigger.
metadata:
  type: reference
  repo: document-extraction
---

`publish_ingestion_event(queue_url, key, ingest_object=None, reason="PutObject"|"DeleteObject")`
in `pipeline/v2/lambdas/document-search-ingestion/src/storage/sqs.py` sends
`{"detail": {"object": {"key": key}, "reason": reason}}` — no bucket field — plus a
`traffic_source=ad_hoc` attribute. The consumer's `__map_reason_to_operation`
(`search-infra-connector/src/externals/sqs.py`) maps `PutObject`/`CopyObject` → INGEST and
`DeleteObject`/`DeleteMarkerCreated` → DELETE; anything else raises `SourceRecognitionError`.

Since RTV-1377 (search-infra-connector #420) the ingestion buckets send **no** S3 notifications, so
this publish is the only thing that triggers ingestion — a write without it is never indexed, and
the old "manual event + real notification" duplicate no longer exists.

Two queue tiers, by document class:
- **Tenant/client-upload docs** (`refresh_client_document_access_control`, `ingest_user_upload`):
  `elastic_ingestion_prioritized_queue_url`, key `type_agnostic/primary_tenant/<uuid>.gzip`, always
  with `ingest_object=s3://<tenant bucket>/<uuid>/chunks.gzip` — the tenant bucket isn't a
  configured default for any consumer `IngestionScheme`.
- **Public/private docs** (`chunk_and_save_document`, `save_and_publish`/`delete_and_publish` in
  `src/management/bucket.py`): `elastic_ingestion_standard_queue_url`, key
  `<public_folder_path|private_folder_path>/<uuid>.gzip`, **no** `ingest_object`. The consumer's
  `__resolve_ingest_obj_type_agnostic` (`src/externals/s3.py`) falls back to
  `INGESTION_SCHEME_CONFIG_MAP[scheme].s3_bucket_name` from the key's second segment
  (`primary_private` → the private bucket), which is why private keys need no pointer.

**Ordering to check on review:** `delete_and_publish` now runs `s3_client.delete_object` *before*
publishing `DeleteObject` (the earlier publish-first `delete_private_object` and its test are gone).
If the publish fails after the delete, a retry finds no object, and nothing else will ever emit the
event — the document can stay searchable in ES. Ask how a failed publish is retried before
accepting changes to this path.
