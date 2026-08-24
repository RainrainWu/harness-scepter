---
name: private-bucket-scheme-resolution
description: The private and public ingestion buckets share ONE standard SQS queue and the consumer resolves IngestionScheme purely from the S3 key's second path segment, bucket-unaware — so a mis-prefixed private object is a batch-abort poison pill.
metadata:
  type: reference
  repo: search-infra-connector
---

- **Both buckets, one queue.** `elasticsearch-ingestion-<env>` and `elasticsearch-ingestion-private-<env>` each get their own EventBridge rule in `terraform/aws_cloudwatch.tf`, but both target the SAME standard queue, and the private rule has no key-prefix filter.
- **Scheme is key-derived, bucket-unaware.** `consume_msgs` reads only `detail.object.key`, never `detail.bucket.name` (though `S3BucketDetail` already parses it), and trusts `path_parts[1]` of `type_agnostic/{scheme}/{uuid}.gzip` as the scheme. So the key must literally contain the scheme token.
- **Two namespaces, easily confused.** A producer writing `type_agnostic/body_search/…` (an `IngestionName` pipeline half) instead of `type_agnostic/primary_private/…` fails `IngestionScheme('body_search')`. See [[ingestion-schemes]].
- **`ingest_scheme` attribute is vestigial for live traffic** — real bucket events carry no attributes at all. See [[sqs-message-attributes]].
- **Poison-pill blast radius.** `SourceRecognitionError` is re-raised out of `consume_msgs`, aborting the whole poll batch with the message undeleted, so it recurs after the visibility timeout. One mis-prefixed private object stalls all standard-queue ingestion, public included. Note this also bypasses the delete-on-permanent handling in `entrypoint.py`, because the failure happens during parsing before any event object exists.
- **Downstream key coupling.** Every `S3GatewayV2` op derives the object key from `scheme.value` and routes private schemes to the private bucket, so resolving the scheme isn't enough — the object must physically live at the canonical key, or the consumer must carry the real notified key as `IngestSource.source_key`.

Cleanest fix is at the producer (write the canonical key). The in-repo defensive fix is making the consumer bucket-aware and carrying the notified key.
