---
name: tfm-aws-ecs-app-v3-dns-and-alarm-contract
description: The DNS hostname construction, ALB/ACM wiring and alarm defaults that tfm-aws-ecs-app v3 gives every 9fin ECS service - needed to verify any root-URL or autoscaling-capacity change without running terraform.
metadata:
  type: reference
  repo: cross-repo
---

`9fin/tfm-aws-ecs-app` is a private repo outside the workspace, so `raw.githubusercontent.com`
returns 0 bytes — fetch with `gh api` or the GitHub MCP `get_file_contents`, ref
`refs/tags/v3` (annotated moving pointer, still `4291ceed` as of 2026-08-31). These facts cost
several calls to rediscover and settle most "is this hostname / capacity change right?" reviews.

Consumed org-wide, so this is cross-repo despite most of it being learned in `chat-retrieval`
and `search-infra-connector`.

**DNS (`__locals.tf`, `route53.tf`, `alb-internal-facing.tf`).** Two independent names per
service, both derived from `dns_subdomain = coalesce(var.subdomain, "${service_name}${review_app_suffix}")`:

- `dns_for_service = "<subdomain>.<dns_for_zone>"` where `dns_for_zone` is
  `environment == "prod" ? domain_root : "${environment}.${domain_root}"` and
  `domain_root = is_customer_facing ? "9fin.com" : "9fin.net"`. Record created only when
  `is_staff_facing` (staff zone) or `is_customer_facing && create_public_service_dns`.
- `internal_dns_for_service = "internal-<subdomain>.<internal_dns_for_zone>"`, always
  `9fin.net`-rooted, created whenever `is_internal_facing`. So a service can be both
  `foo.9fin.net` and `internal-foo.9fin.net` at once — a root-URL local must pick the one
  matching the intended audience, not just "the service's hostname".

The two zone ternaries collapse to the same expression **only** when `is_customer_facing` is
false. A repo-side `dns_zone` local that hardcodes `9fin.net` is therefore correct today but
silently wrong if the service ever goes customer-facing.

Internal ALB has a real HTTPS listener on 443 using a hardcoded wildcard cert
(`*.9fin.net` prod / `*.staging.9fin.net` non-prod), with a listener rule whose `host_header`
condition is exactly `internal_dns_for_service` — so `https://internal-…` URLs are valid, and
a hostname typo yields the listener's default 404, not a TLS error. Port 80 is a 404 unless
`internal_alb_https_redirect`. ALB target-group health check is `GET /` (var
`target_container_healthcheck_path`, default `"/"`) with matcher `200,299`.

**Alarms — the part that bites on a capacity change.** `ecs-service.tf` sets
`desired_count = var.service_autoscaling_capacity_min`, so min/max is not merely a bound.
Defaults, none of which the caller usually overrides:

- `var.alarms.enabled = true`, and **`cpu_util_high` / `memory_util_high` default to enabled
  at threshold 80% over 1 x 300s** → real `aws_cloudwatch_metric_alarm`s named
  `<env>-<deployment>-ecs-{cpu,memory}-util-high` firing to the module's SNS topic. Cutting
  task count concentrates load per task, so a deliberate scale-in for a migration window can
  trip these. Always check them before approving a min/max reduction.
- `var.create_signoz_alarms = false` by default — the SigNoz `ecs_cpu_high`/`ecs_memory_high`
  alerts do **not** exist unless the caller opts in. Don't assume a SigNoz page.
- `alerting-autoscaling.tf` forwards *every* Application Auto Scaling activity for the service
  to SNS with no direction filter, so scale-in generates notifications too.
- Deployment defaults: circuit breaker on with rollback, `minimum_healthy_percent = 66`,
  `maximum_percent = 200`, `wait_for_steady_state = true`, 15m timeouts. At `desired_count = 1`
  the 200% ceiling still permits two tasks during a rollout — so "pin to 1 task" does not by
  itself guarantee a single container is running, only a single container of the *new* image.

See [[arize-phoenix-ecs-scaling-facts]] for the 75%-of-task-size autoscaling targets.

**Scalable-target `resource_id`, for locally-owned alarms/policies bypassing the module's
autoscaling passthrough (confirmed via `ecs-service.tf` + `__locals.tf` + the vendored
`terraform-aws-modules/ecs/aws//modules/service` v7.6.0 source, search-infra-connector
RTV-1239).** `ecs-service.tf` passes `name = local.deployment_name` straight into the
community module's `aws_ecs_service`, which sets `name = var.name` with **no further
postfix** — `disable_v7_default_name_description` only affects IAM-role/security-group
names, never the service name. So a hand-rolled `aws_appautoscaling_policy`/
`aws_cloudwatch_metric_alarm` pair that needs `resource_id = "service/<cluster>/<svc>"`
can safely reconstruct it as
`"service/${module.aws_account_data.fargate_cluster_name}/${var.service_name}${var.review_app_suffix}"`
(cluster name from a root-level `module "aws_account_data"` invocation with the same
source/version as the one nested inside tfm-aws-ecs-app — deterministic, so both resolve
identically) — **provided `review_app_suffix` is left at its `""` default**, matching
`local.deployment_name = "${var.service_name}${var.review_app_suffix}"`. Verify this every
time rather than trusting it from memory: a future module version could still add a
suffix.
