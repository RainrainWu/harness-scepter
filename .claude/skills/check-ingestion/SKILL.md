---
name: check-ingestion
description: Check whether the `es-ingestion-consumer` ECS service in `search-infra-connector` is healthy by inspecting recent CloudWatch logs and ECS task metrics in both staging and prod. Triggers when the user runs `/check-ingestion`, or asks something like "is ingestion still working", "is the consumer healthy", "are SQS messages being processed".
allowed-tools:
  - Bash(date:*)
  - mcp__cloudwatch-workloads-staging__describe_log_groups
  - mcp__cloudwatch-workloads-staging__execute_log_insights_query
  - mcp__cloudwatch-workloads-staging__get_logs_insight_query_results
  - mcp__cloudwatch-workloads-staging__get_metric_data
  - mcp__cloudwatch-workloads-prod__describe_log_groups
  - mcp__cloudwatch-workloads-prod__execute_log_insights_query
  - mcp__cloudwatch-workloads-prod__get_logs_insight_query_results
  - mcp__cloudwatch-workloads-prod__get_metric_data
metadata:
  author: Rain Wu (rain@9fin.com)
  version: 1.0.0
  category: ops
  tags: [observability, cloudwatch, ecs, search-infra-connector]
---

# Check Ingestion

## Purpose

Quickly answer "is the `es-ingestion-consumer` ECS service still ingesting fine?" by looking at the last 15 minutes of CloudWatch logs and ECS task metrics in **both staging and prod**, then producing a single short health report. The skill is read-only — no writes, no AWS-state changes, no files created.

The target service is the ECS consumer defined in `~/Repositories/9fin/search-infra-connector/terraform/document_ingestion_infra/aws_ecs.tf` (Terraform local: `es-ingestion-consumer`; runtime `SERVICE_NAME=es_ingestion_consumer`; entrypoint `src/entrypoint.py consume_messages`). Its CloudWatch logs are written by the ECS task via `awslogs`, and ECS task metrics live in the `ECS/ContainerInsights` namespace.

## Defaults and overrides

- **Environment(s):** both `staging` and `prod` (parallel). If the user passes a single env in `$ARGUMENTS` (e.g. `/check-ingestion prod`), use only that one.
- **Time window:** last **15 minutes**. If the user passes a duration in `$ARGUMENTS` (e.g. `/check-ingestion 1h`, `/check-ingestion prod 30m`), parse and use it. Accept `Nm` / `Nh`.
- Do **not** ask `AskUserQuestion` — defaults are sensible and the user invoked the skill to get a fast answer.

## Behavior

Single foreground run. Output one terse health report to the chat (no files written). Run staging and prod queries in parallel where possible.

## Instructions

Copy this checklist and check off items as you complete them:

```markdown
Task Progress:
- [ ] Step 1: Resolve env(s) and time window from $ARGUMENTS
- [ ] Step 2: Discover the log group name in each env
- [ ] Step 3: Run logs + ECS metric queries in parallel
- [ ] Step 4: Collect query results and assemble the verdict
- [ ] Step 5: Report
```

### Step 1: Resolve env(s) and time window

Parse `$ARGUMENTS`. Tokens:
- `staging` or `prod` → restrict to that env. Both if neither given.
- Duration `Nm` or `Nh` → that window. `15m` if not given.

Compute the time window as Unix epoch seconds. Use `date -u +%s` for `now`, subtract the window in seconds. Most CloudWatch MCP tools accept either ISO timestamps or epoch — prefer epoch to avoid timezone ambiguity.

### Step 2: Discover the log group name

The `tfm-aws-ecs-app` Terraform module names the log group; we don't hardcode the path here. For each env, call the matching `describe_log_groups` (prefix `es-ingestion-consumer` or `/aws/ecs/es-ingestion-consumer` or `/ecs/`). Pick the log group whose name contains `es-ingestion-consumer`. If multiple match (e.g. a `firelens` sidecar), prefer the one whose name does **not** contain `firelens` / `otel` / `init`.

If no log group is found, say so and stop for that env — do **not** fabricate a name.

### Step 3: Run queries in parallel

For each env, fire the following calls in parallel (single message, multiple tool uses):

**(a) Errors and exceptions** — `execute_log_insights_query` against the log group:
```
fields @timestamp, level, event, exception, @message
| filter level = "error" or @message like /Traceback/ or @message like /Exception/
| sort @timestamp desc
| limit 50
```

**(b) Success markers** — second `execute_log_insights_query` against the same log group. The consumer uses structlog JSON; the meaningful "still working" log lines are emitted from `src/entrypoint.py` and `src/use_cases/ingestion.py`:
```
fields @timestamp, event, count, source
| filter event in ["consumed events from queue", "finished processing batch"]
   or event like /indexed .* vectors/
| stats count() as n by event
```
If the structured `event` field isn't indexed (older deploys may log to `@message`), fall back to a `@message like /…/` filter using the same literals.

**(c) Restart / startup markers** — third query: any line containing "consume_messages starting" / "consumer started" / "OOMKilled" / "exit code" indicates a recent task restart.
```
fields @timestamp, @message
| filter @message like /consume_messages/ or @message like /OOMKilled/ or @message like /exit code/
| sort @timestamp desc
| limit 20
```

**(d) ECS task metrics** — `get_metric_data` from `ECS/ContainerInsights`:
- `RunningTaskCount` with dimensions `ServiceName=es-ingestion-consumer`, `ClusterName=<env-cluster>` — average over window.
- `DesiredTaskCount` — same dimensions.
- (Optional) `CpuUtilized` / `MemoryUtilized` — only mention if anomalous (>90%).

The cluster name typically follows the env (`platform-v2-staging` / `platform-v2-prod` or similar). If you don't know it, request the metric without `ClusterName` — CloudWatch will return per-cluster series, and you can pick the one whose tasks are non-zero.

`execute_log_insights_query` is async — capture each `queryId` and call `get_logs_insight_query_results` to fetch results. Poll with a short backoff (the MCP usually returns fast for 15-minute windows).

### Step 4: Verdict assembly

For each env, decide health using these rules:
- **GREEN** — `RunningTaskCount == DesiredTaskCount` AND zero `error`-level lines AND at least one success-marker event observed in the window.
- **YELLOW** — tasks healthy but **no** success markers in the window (could be a quiet period — say so explicitly, don't claim broken), OR a handful (<5) of recoverable errors with success markers still present.
- **RED** — `RunningTaskCount < DesiredTaskCount`, OR `Traceback`/`error` lines dominate, OR no log lines at all in the window (silent failure).

### Step 5: Report

Output a compact report. Keep it under ~20 lines total. Use this shape:

```
### es-ingestion-consumer — last <window>

**staging:** GREEN/YELLOW/RED
- tasks: running N / desired N
- success markers: <e.g. "consumed events from queue ×42, indexed N vectors ×17">
- errors: <count, or "none">; if any, include 1 representative line
- restarts: <yes/no, with timestamp if yes>

**prod:** GREEN/YELLOW/RED
- … same shape …
```

Close with **one sentence** of verdict ("ingestion looks healthy in both envs", or "prod is degraded — N tasks down, see Traceback at <ts>"). Nothing else — no diagram dumps, no full log lines unless they're the representative error line.

If the user asked a follow-up question (e.g. "why?"), you may dig deeper with further queries — but the default flow stops at the report.

## Failure modes to handle

- **MCP not connected for an env:** report `<env>: unreachable (cloudwatch-workloads-<env> MCP not connected)` and continue with the other env.
- **No log group found:** see Step 2 — say so, do not guess.
- **Empty time window:** if zero log lines at all, that's a RED signal (consumer is silent). Don't report GREEN just because there were "no errors".
