---
name: sic-sqs-retry-window
description: SIC ingestion queues' outage-absorption window is visibility_timeout x maxReceiveCount (3600s x 3 ~ 3h); shortening visibility on failure collapses it unless maxReceiveCount rises; ECS task IAM lacks sqs:ChangeMessageVisibility
metadata:
  type: reference
  repo: search-infra-connector
---

The four `elasticsearch_ingestion*` queues (`terraform/aws_sqs.tf`) pair `visibility_timeout_seconds = 3600` with `maxReceiveCount = 3`. A failed message is never nacked, so today it reaches the DLQ about 3h after first receipt. That 3h is the only thing absorbing a real ES or EIS outage. Nothing in code says so.

**Why it matters:** if you shorten visibility on failure (RTV-1483, backoff via ChangeMessageVisibility; PR #430 still open 2026-10-12), the same 3 receives DLQ in minutes. Exponential backoff needs `maxReceiveCount` raised with it. With a 30s base, doubling, and a 3600s cap, maxReceiveCount=8 gives about 2h and 9 gives about 3h. A crash or OOM never nacks, so it still waits the full 3600s per receive. A higher maxReceiveCount therefore also lengthens a poison-pill crash loop.

**IAM trap:** the consumer task policy (`terraform/document_ingestion_infra/aws_iam.tf`) grants Receive, Send, Delete, GetQueueAttributes and GetQueueUrl. It does NOT grant `sqs:ChangeMessageVisibility`, which the batch variant also needs. Without the grant every nack is AccessDenied. Unit tests won't catch this.

**How to apply:** any retry-timing change on these queues has to cover all three parts: code, `maxReceiveCount` in the root `terraform/`, and IAM in `document_ingestion_infra/`. Those are two different Terraform roots. See [[sic-error-classification-by-exception-class]].
