---
name: ingestion-queue-routing-and-ecs-autoscaling
description: In search-infra-connector the ingestion queue tier is chosen by whoever sends the message (producer queue URL, or the consumer re-publishing to its source queue) while the consumer polls a hard-coded tier order; plus how tfm-aws-ecs-app v3 exposes autoscaling and scale-to-zero.
metadata:
  type: reference
  repo: search-infra-connector
---

## Queue tier is chosen by the sender; the poll order is hard-coded

- No EventBridge routing remains for the ES-ingestion queues (#420). The **sender** picks the tier by
  queue URL: document-extraction sends public saves/deletes to standard
  (`settings.elastic_ingestion_standard_queue_url`) and tenant chunks to prioritized; SIC's own
  follow-ups (`standardize`, typed-delete cascade, inference continuation) go back to
  `event_ingestion.source_queue`, so a document stays on the tier it entered. Backfill/catch-up sends
  to backfill. A new tier is therefore a producer-side decision plus a queue, not a routing rule.
- Root `terraform/env/<env>/config.tfvars` carries the four `sqs_queue_url_elasticsearch_ingestion*`
  URLs.
- The consumer does **not** decide routing. `use_cases/job.py:poll_jobs` polls a **hardcoded**
  `poll_plan` tuple (INSTANT→PRIORITIZED→STANDARD→BACKFILL, long-poll only on STANDARD). To make a
  consumer poll a different set, `poll_jobs`/`consume_messages` must take a queue profile; adding an
  `IngestionJobQueue` member alone changes nothing.

## tfm-aws-ecs-app v3 autoscaling contract

`tfm-aws-ecs-app` v3's `ecs-service.tf` passes `autoscaling_policies` **straight through** to upstream
`terraform-aws-modules/ecs/aws//modules/service`, and sets
`desired_count = var.service_autoscaling_capacity_min`. So **`service_autoscaling_capacity_min = 0`
gives scale-to-zero at rest** (SIC's `ecs_autoscaling_capacity_min` defaults to 2). `default_autoscaling`
only offers CPU/memory target-tracking; a queue-depth policy needs a custom `autoscaling_policies` map
shaped for the upstream module — a `customized_metric_specification` on
`ApproximateNumberOfMessagesVisible`, or metric-math backlog-per-task. Pure target-tracking from 0→1 is
a known AWS wrinkle; scaling out from zero on an SQS backlog usually wants step scaling or the
backlog-per-task expression. The module pin is a floating major tag — see [[tfm-moving-major-tag]].
