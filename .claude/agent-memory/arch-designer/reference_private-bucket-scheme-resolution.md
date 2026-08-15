---
name: private-bucket-scheme-resolution
description: search-infra-connector — private & public ingestion buckets share ONE standard SQS queue; consumer resolves IngestionScheme purely from the S3 key's 2nd path segment (bucket-unaware), so a mis-prefixed private object is a batch-abort poison pill
metadata:
  type: reference
  repo: search-infra-connector
---

Architectural hazard behind the type-agnostic ingestion consumer (root cause of DOCS-1171):

- **Both buckets, one queue.** `elasticsearch-ingestion-<env>` and `elasticsearch-ingestion-private-<env>` each have their own EventBridge rule in `terraform/aws_cloudwatch.tf`, but both targets point at the SAME queue (`aws_sqs_queue.elasticsearch_ingestion`, the STANDARD tier). The private rule has NO key-prefix filter.
- **Scheme is key-derived, bucket-unaware.** `externals/sqs.py.consume_msgs` reads only `body["detail"]["object"]["key"]` (never `detail.bucket.name`, though `S3Notification`/`S3BucketDetail` already parse it). `__resolve_ingest_scheme(message_attributes, path_parts[1])` trusts `path_parts[1]` (the 2nd path segment of `type_agnostic/{scheme}/{uuid}.gzip`) as the `IngestionScheme` value. So the S3 key must literally contain the scheme token (`primary`, `primary_private`, ...).
- **Two namespaces, easily confused.** `IngestionName` values are `<data_source>-<pipeline>` compounds (`private_pdfs-body_search`); `IngestionScheme` values are single tokens (`primary_private`). They are bridged only by `EVENT_INGESTION_SCHEME_FORWARD_CONFIG_MAP`. A producer that writes `type_agnostic/body_search/...` (pipeline half) instead of `type_agnostic/primary_private/...` fails `IngestionScheme('body_search')`.
- **`ingest_scheme` attribute is vestigial for live traffic.** `__encode_message_attributes` never emits it, and real S3→EventBridge→SQS events carry NO custom SQS attributes (message_attributes={}). The attribute override only reaches the consumer via an explicit producer (populate/backfill) — never the live bucket-event path. See [[sqs-message-attributes]].
- **Poison-pill blast radius.** `SourceRecognitionError` is re-raised out of `consume_msgs` (aborts the whole poll batch, message not deleted → recurs after visibility timeout). One mis-prefixed private object stalls ALL standard-queue ingestion, public included.
- **Downstream key coupling.** Every `S3GatewayV2` op derives the object key from `scheme.value` and routes private schemes to the private bucket (`__resolve_ingest_obj_type_agnostic`). So resolving the scheme is not enough — the object must physically live at `type_agnostic/primary_private/{uuid}.gzip`, OR the consumer must set `IngestSource.source_key` to the actual notified key.

Cleanest fix is at the producer (write the canonical `type_agnostic/primary_private/...` key). In-repo defensive fix = make the consumer bucket-aware and carry the real notified key as `source_key`. See also [[ingestion-schemes]].
