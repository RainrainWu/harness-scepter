---
name: tfm-aws-ecs-app-v3-autoscaling-limits
description: tfm-aws-ecs-app@v3 autoscaling constraints (desired_count ignored, no autoscaling toggle, empty policy map installs CPU/memory defaults) and the locally-owned step-scaling-from-zero pattern, which was designed but never merged
metadata:
  type: reference
  repo: search-infra-connector
---

`tfm-aws-ecs-app` (`?ref=v3`, v3.20.0 at 2026-10-12) wraps upstream `terraform-aws-modules/ecs//modules/service` 7.6.0; SIC uses it in `document_ingestion_infra/` and `es_otel_collector/`.

- **`desired_count` is always ignored.** Upstream `aws_ecs_service` sets `ignore_changes = [desired_count]` unconditionally, so a later apply does not reset an autoscaled or in-flight task to `service_autoscaling_capacity_min`.
- **Autoscaling cannot be turned off via the wrapper.** v3 exposes no `enable_autoscaling`, `autoscaling_suspended_state` or `autoscaling_scheduled_actions`; the module always registers the scalable target (min = `min(capacity_min, desired_count)`) and always creates policies.
- **An EMPTY `autoscaling_policies` map installs CPU and memory target-tracking defaults** (`ecs-service.tf` ternary on `length(var.autoscaling_policies) == 0`). Those cannot wake from zero and fight local step policies, so keep the map non-empty — a minimal inert `StepScaling` entry (no alarm wired) holds the slot.

**Scale-from-zero pattern — RTV-1239, PR #362 closed unmerged; nothing on `main` uses it.** If revived: declare `aws_appautoscaling_policy` + `aws_cloudwatch_metric_alarm` locally (plain strings, `scalable_dimension = "ecs:service:DesiredCount"`, `service_namespace = "ecs"`, `depends_on = [module.<ecs_app>]`).
- `resource_id = service/<cluster>/<service_name>`, cluster from `module.aws_account_data.fargate_cluster_name` (`document_ingestion_infra/__data.tf`, account-data `v2.4.0`). A wrong string attaches to a non-existent target and applies clean — the silent failure.
- Wake alarm (`>= 1` visible) → `treat_missing_data = "notBreaching"`; idle alarm → `"breaching"`, else it sits INSUFFICIENT_DATA and never scales to 0.
- Idle must be metric math `visible + not_visible` (each `Maximum`) `< 1`. Visible-only reads 0 while a long message is in flight, scales the task to 0 mid-processing, and loops on every redelivery after the 1h visibility timeout.
