---
name: tfm-aws-ecs-app-v3-dns-and-alarm-contract
description: The DNS hostname construction, ALB wiring and alarm defaults tfm-aws-ecs-app v3 gives every 9fin ECS service — needed to verify any root-URL or autoscaling-capacity change without running terraform.
metadata:
  type: reference
  repo: cross-repo
---

`9fin/tfm-aws-ecs-app` is a private repo outside the workspace, so `raw.githubusercontent.com`
returns 0 bytes — fetch with `gh api` or the GitHub MCP, ref `refs/tags/v3` (an annotated moving
pointer; deref it). Consumed org-wide.

**DNS — two independent names per service**, both derived from
`dns_subdomain = coalesce(var.subdomain, local.deployment_name)` (`deployment_name =
"${service_name}${review_app_suffix}"`), each prefixed by `dns_migration_prefix` (`"migration-"`
while `is_ongoing_migration_from_classic`, else `""`):

- `dns_for_service = "<prefix><subdomain>.<dns_for_zone>"`, where `dns_for_zone` is
  `environment == "prod" ? domain_root : "${environment}.${domain_root}"` and
  `domain_root = is_customer_facing ? "9fin.com" : "9fin.net"`. Created only when
  `is_staff_facing` or (`is_customer_facing && create_public_service_dns`).
- `internal_dns_for_service = "internal-<prefix><subdomain>.<internal_dns_for_zone>"`, always
  `9fin.net`-rooted (`<env>.9fin.net` outside prod), created whenever `is_internal_facing`.

So a service can be both `foo.9fin.net` and `internal-foo.9fin.net` at once — a root-URL local
must pick the one matching the intended audience. The two zone ternaries collapse to the same
expression **only** when `is_customer_facing` is false, so a repo-side `dns_zone` local
hardcoding `9fin.net` is correct today and silently wrong the day the service goes
customer-facing.

The internal ALB has a real HTTPS listener on 443 with a hardcoded wildcard cert (`*.9fin.net`
prod / `*.staging.9fin.net` non-prod) and a listener rule whose `host_header` is exactly
`internal_dns_for_service` — so a hostname typo yields the listener's default **404, not a TLS
error**. Port 80 is a 404 unless `internal_alb_https_redirect`. Target-group health check is
`GET /` (`target_container_healthcheck_path`) with matcher `200,299`.

**Alarms — the part that bites on a capacity change.** `ecs-service.tf` sets
`desired_count = var.service_autoscaling_capacity_min`, so min/max is not merely a bound.

- `var.alarms.enabled = true`, and **`cpu_util_high` / `memory_util_high` default to enabled at
  80% over 1 × 300s** → real alarms named `<env>-<deployment>-ecs-{cpu,memory}-util-high` firing
  to the module's SNS topic. Cutting task count concentrates load per task, so a deliberate
  scale-in for a migration window trips these. Check before approving a min/max reduction.
- `var.create_signoz_alarms = false` by default — the SigNoz `ecs_*_high` alerts do **not** exist
  unless the caller opts in. Don't assume a SigNoz page.
- `alerting-autoscaling.tf` forwards *every* Application Auto Scaling activity to SNS with no
  direction filter, so scale-in notifies too.
- Deployment defaults: circuit breaker on with rollback, `minimum_healthy_percent = 66`,
  `maximum_percent = 200`, `wait_for_steady_state = true`, 15m timeouts. At `desired_count = 1`
  the 200% ceiling still permits two tasks during a rollout, so "pin to 1 task" does not
  guarantee one running container — only one container of the *new* image.

See [[arize-phoenix-ecs-scaling-facts]] for the 75%-of-task-size autoscaling targets and why a
task-size bump can scale a service *in*.

**Scalable-target `resource_id`, for locally-owned alarms/policies bypassing the module's
autoscaling passthrough.** `ecs-service.tf` passes `name = local.deployment_name` straight into
the community module's `aws_ecs_service`, which sets `name = var.name` with **no postfix**
(`disable_v7_default_name_description` affects only IAM-role/SG names). So a hand-rolled
`aws_appautoscaling_policy` can reconstruct
`"service/${module.aws_account_data.fargate_cluster_name}/${var.service_name}${var.review_app_suffix}"`
— **provided `review_app_suffix` is at its `""` default**. Re-verify this each time rather than
trusting it: a future module version could add a suffix.
