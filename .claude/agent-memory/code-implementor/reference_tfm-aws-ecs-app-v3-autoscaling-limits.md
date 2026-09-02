---
name: tfm-aws-ecs-app-v3-autoscaling-limits
description: tfm-aws-ecs-app@v3 autoscaling constraints and the shipped pattern for locally-owned step-scaling-from-zero (policies + SQS alarms + resource_id) since the module exposes no policy ARNs
metadata:
  type: reference
  repo: search-infra-connector
---

The `tfm-aws-ecs-app` module (`git::https://github.com/9fin/tfm-aws-ecs-app.git?ref=v3`) wraps upstream `terraform-aws-modules/ecs//modules/service` v7.6.0. Findings from RTV-1239 (huge-document consumer, scale 0->1 on SQS depth):

- **`desired_count` is always ignored.** Upstream `aws_ecs_service` sets `lifecycle { ignore_changes = [desired_count] }` unconditionally. So a later `terraform apply` will NOT reset an autoscaled/in-flight task back to `service_autoscaling_capacity_min`. The common "apply kills the running task" fear does not apply here.

- **Autoscaling cannot be turned off via the wrapper.** v3 exposes no `enable_autoscaling`, `autoscaling_suspended_state`, or `autoscaling_scheduled_actions` passthrough. Upstream `enable_autoscaling` defaults true, so the module always registers the `aws_appautoscaling_target` (min = `min(capacity_min, desired_count)`, max = `max(capacity_max, desired_count)`; with capacity_min=desired=0 you get min=0) and always creates policies.

- **`autoscaling_policies` (type any) suppresses the default CPU/memory target-tracking only when non-empty.** The wrapper's `[tostring(length(var.autoscaling_policies) == 0)]` ternary means an EMPTY map installs both CPU and memory `TargetTrackingScaling` defaults — which can't wake from zero and fight any locally-owned step policies on the same target. So the passthrough must stay non-empty. Upstream submodule fields are `optional()` except `step_adjustment[].scaling_adjustment`, so a minimal inert `StepScaling` entry (no alarm wired to it → never fires) is enough to hold the slot.

- **Scale-from-zero solution (RTV-1239, shipped):** don't wait for a module change. `aws_appautoscaling_policy` needs only plain strings — `resource_id`, `scalable_dimension = "ecs:service:DesiredCount"`, `service_namespace = "ecs"` — none of them module outputs. So declare the step policies AND the `aws_cloudwatch_metric_alarm`s LOCALLY, attached to the target the module already registered, and `depends_on = [module.<ecs_app>]`. The module still can't expose its own policy ARNs, but you don't need them.

- **Scalable-target `resource_id` = `service/${cluster}/${service_name}`** where `service_name = "${var.service_name}${var.review_app_suffix}"` (no suffix for these services) and cluster = `module.aws_account_data.fargate_cluster_name` = `"${environment}-fargate-${region}"` for classic accounts (422697756335 staging / 120164740782 prod). Getting this string wrong is the silent-failure mode: the policy attaches to a non-existent target, everything applies clean, and the wake path never fires. `document_ingestion_infra/__data.tf` already instantiates `module.aws_account_data` (ref v2.3.4) exposing `fargate_cluster_name` — reference it rather than re-interpolating.

- **SQS alarm `treat_missing_data`:** an empty/inactive queue stops emitting datapoints. Wake alarm (`>= 1` on `ApproximateNumberOfMessagesVisible`) → `notBreaching` (missing = no work, else it pins at 1); idle alarm (`< 1`) → `breaching` (missing = drained, else it sits INSUFFICIENT_DATA and never scales to 0).

- **Idle/scale-in must sum visible + not-visible, never visible-only.** An in-flight message is NotVisible, so `ApproximateNumberOfMessagesVisible` reads 0 while a long document processes. A visible-only idle alarm scales the task to 0 mid-processing; the message is redelivered after the queue's visibility timeout (1h here) and killed again — an invisible loop that never completes. For documents big enough to need this consumer, exceeding the idle window is the expected case, not an edge case. Use a metric-math alarm `expression = "visible + not_visible"` (each `stat = "Maximum"`, per-metric `period`) with `LessThanThreshold 1`, `treat_missing_data = "breaching"`. Once in-flight work is protected this way, the evaluation window and scale-in cooldown are only flap debounce (RTV-1239 uses 2×300s window, 60s cooldown), not the in-flight guard.
