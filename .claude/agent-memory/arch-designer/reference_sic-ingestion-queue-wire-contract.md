---
name: sic-ingestion-queue-wire-contract
description: The ES-ingestion SQS body contract after RTV-1377 (no bucket notifications; producers and the consumer self-publish) — three raw `detail` fields, a key-derived bucket-unaware scheme that makes a bad key a batch-abort poison pill, DELETE ordering, and the S3-only branches now dead.
metadata:
  type: reference
  repo: search-infra-connector
---

Since #414/#420/#421 (merged 2026-10-08) nothing reaches the four ES-ingestion queues from S3; every
message is producer-sent. Verified on origin/main 2026-10-12.

- **Body contract is three fields.** `SQSGateway.consume_msgs` (`src/externals/sqs.py`) does
  `json.loads` and reads `detail.object.key`, `detail.reason`, optional `detail.requester` — never
  `S3Notification`. document-extraction sends exactly `{"detail": {"object": {"key"}, "reason"}}` from
  its one choke point `pipeline/v2/lambdas/document-search-ingestion/src/storage/sqs.py::publish_ingestion_event`.
  SIC's own `S3Notification.simulate_s3_notification` fills in the rest as decoration.
  `S3Notification` the parse model must stay: `externals/serverless.py` parses the SAM Lambdas'
  transcripts/SEC events, which still come from real EventBridge rules in `terraform/aws_cloudwatch.tf`.
- **Scheme is key-derived and bucket-unaware.** For `type_agnostic/{scheme}/{uuid}.gzip` the scheme is
  `path_parts[1]` unless an `ingest_scheme` attribute overrides it, and the bucket is never read. An
  external object is reached only through the `ingest_object` attribute (`s3://bucket/key`). Every
  `S3GatewayV2` op derives its key from `scheme.value` and routes private schemes to the private bucket,
  so the object must sit at the canonical key, or `ingest_object` must point at it. `IngestionName`
  tokens like `body_search` are not schemes (see [[ingestion-schemes]]).
- **Bad key = poison pill.** An unknown scheme raises `SourceRecognitionError`, which `consume_msgs`
  re-raises, aborting the whole poll batch undeleted, so it recurs every visibility timeout and stalls
  that queue for everyone. It fails during parsing, before `entrypoint.py`'s delete-on-permanent
  handling can run. See [[sqs-message-attributes]] for per-message vs batch error routing.
- **DELETE ordering.** Both consumer delete paths HEAD the S3 object and skip if it still exists, so a
  producer must send `DeleteObject` only *after* the S3 delete, or the ES doc is orphaned
  (document-extraction's `delete_and_publish` does this).
- **Dead S3-only branches still on main:** the `Lifecycle Expiration` skip, the `CopyObject` /
  `DeleteMarkerCreated` reasons, the `requester == AWS_ACCOUNT_ID_PROD` check feeding
  `is_replicated_from_prod` and the staging bypass in `entrypoint.process_event`, and "absent
  `traffic_source` means S3_EVENTS" (every producer now sets it). Safe to remove once the queues and
  DLQ drained (4-day retention past the 2026-10-08 prod apply).
