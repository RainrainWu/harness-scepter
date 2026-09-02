---
name: ingestion-queue-routing-and-ecs-autoscaling
description: In search-infra-connector, which ingestion SQS queue a bucket event lands in is decided ONLY by EventBridge event patterns (aws_cloudwatch.tf), never in app code; and how the tfm-aws-ecs-app v3 module exposes autoscaling / scale-to-zero for the ECS consumer.
metadata:
  type: reference
  repo: search-infra-connector
---

## Queue routing is EventBridge-only, and rules must be mutually exclusive

- The ECS consumer (`consume-messages`) does NOT decide which queue an S3 object goes to. `use_cases/job.py:poll_jobs` polls a **hardcoded** `poll_plan` tuple (INSTANT→PRIORITIZED→STANDARD→BACKFILL) — that tuple is the *only* queue-selection point in the app. To make a consumer poll a different queue set (e.g. a huge-doc service), `poll_jobs`/`consume_messages` must be parameterised with a queue profile; adding an `IngestionJobQueue` enum member alone changes nothing.
- The queue is chosen by `aws_cloudwatch_event_rule` patterns in `terraform/aws_cloudwatch.tf`. Each rule targets one queue. EventBridge has **no rule priority** — every matching rule fires — so tiers are kept disjoint by mutually-exclusive patterns: STANDARD uses `key anything-but wildcard *experiment*`, INSTANT uses `key wildcard *experiment*|*test*`. Any new routing tier (e.g. by `detail.object.size` numeric match) must add the inverse condition to the STANDARD **and** private rules, or huge objects get double-delivered.
- Signal available at EventBridge time: S3 key (prefix/wildcard) and `detail.object.size` (numeric matchers supported). DELETE events (`DeleteObject`/`DeleteMarkerCreated`) carry **no** `size`, so a `size >= T` rule never matches deletes — huge-doc deletes fall to STANDARD, which is fine (deletes are cheap), but non-huge rules must keep matching size-absent events (`$or` size<T OR size exists:false) or deletes get dropped.
- Both public and private buckets feed the SINGLE standard queue; the private rule has no key filter. See [[private-bucket-scheme-resolution]] and [[sqs-message-attributes]].

## tfm-aws-ecs-app v3 autoscaling / scale-to-zero contract

- `terraform/document_ingestion_infra/aws_ecs.tf` calls `git::https://github.com/9fin/tfm-aws-ecs-app.git?ref=v3`. That module's `ecs-service.tf` passes `autoscaling_policies` **straight through** to upstream `terraform-aws-modules/ecs/aws//modules/service` v7.6.0, and sets `desired_count = var.service_autoscaling_capacity_min`.
- So **`service_autoscaling_capacity_min = 0` gives scale-to-zero at rest.** `default_autoscaling` only offers CPU/memory target-tracking (`target_value_cpu`, cooldowns). A queue-depth policy needs a custom `autoscaling_policies` map (type `any`) shaped for the upstream module — a `customized_metric_specification` on SQS `ApproximateNumberOfMessagesVisible`, or a metric-math backlog-per-task.
- Caveat: pure target-tracking scaling from 0→1 is a known AWS wrinkle; scaling out from zero on an SQS backlog usually wants step scaling or a backlog-per-task math expression. This is NOT a copy of the existing CPU policy — treat as new shape to gate.
- Fargate 4 vCPU (4096) supports 8192–30720 MB in 1 GB steps, so 4096/30720 is a valid task size.
