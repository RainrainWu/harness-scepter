---
name: check-ingestion
description: Check whether the `es-ingestion-consumer` ECS service in `search-infra-connector` is healthy by inspecting recent CloudWatch logs, ECS task metrics, and the depth/age of the four ingestion SQS queues (standard, prioritized, backfill, and DLQ) in one chosen environment (staging or production — asks first). Delegates the queries to a background subagent and relays the health report when it completes. Triggers when the user runs `/check-ingestion`, or asks something like "is ingestion still working", "is the consumer healthy", "are SQS messages being processed", "is the ingestion DLQ filling up", "is the queue backing up".
allowed-tools:
  - Agent
  - AskUserQuestion
  - Bash(date:*)
  - mcp__cloudwatch-production__describe_log_groups
  - mcp__cloudwatch-production__execute_log_insights_query
  - mcp__cloudwatch-production__get_logs_insight_query_results
  - mcp__cloudwatch-production__get_metric_data
  - mcp__cloudwatch-staging__describe_log_groups
  - mcp__cloudwatch-staging__execute_log_insights_query
  - mcp__cloudwatch-staging__get_logs_insight_query_results
  - mcp__cloudwatch-staging__get_metric_data
metadata:
  author: Rain Wu (rain@9fin.com)
  version: 4.3.0
  category: ops
  tags: [observability, cloudwatch, ecs, search-infra-connector]
---

# Check Ingestion

## Purpose

Answer "is `es-ingestion-consumer` still ingesting fine?" for **one** environment by inspecting the final 1-hour slice of CloudWatch logs (anchored at the most recent log entry, not at `now`), ECS task metrics, and the depth/age of the four ingestion SQS queues (`elasticsearch_ingestion-queue`, `elasticsearch_ingestion_prioritized-queue`, `elasticsearch_ingestion_backfill-queue`, `elasticsearch_ingestion_dlq`), then producing one short health report. Read-only — no writes, no AWS state changes, no files created.

Why the queues matter: a quiet log window can be healthy idle *or* a stalled consumer — the queues disambiguate. A growing DLQ means messages are failing repeatedly; a climbing backlog with rising oldest-message age means the consumer can't keep up, even when logs look clean.

Why anchor at the last log: a consumer that went quiet 30 minutes ago has zero activity in `now - 1h → now`, which would falsely flag RED. Walking back from the last log gives a meaningful window even for idle / paused services.

Target service: ECS consumer defined in `~/Repositories/9fin/search-infra-connector/terraform/document_ingestion_infra/aws_ecs.tf` (Terraform local: `es-ingestion-consumer`; runtime `SERVICE_NAME=es_ingestion_consumer`; entrypoint `src/entrypoint.py consume_messages`). Logs via `awslogs`; ECS task metrics in `ECS/ContainerInsights`.

## Critical rules

1. **Delegate the queries to the `ingestion-inspector` agent.** Main thread resolves the env, spawns `ingestion-inspector` (ingestion-consumer mode) with `run_in_background: true`, then ends its turn. The agent runs the CloudWatch queries (logs + ECS task metrics + the four SQS-queue metrics); the main thread relays the report when the agent completes.
2. **Ask for env first.** Run against **one** env per invocation — never both. If `$ARGUMENTS` doesn't name an env, call `AskUserQuestion` once. There is no sensible default.
3. **Use the env-matched CloudWatch MCP.** `staging` → `mcp__cloudwatch-staging__*`; `production` → `mcp__cloudwatch-production__*`. The agent picks; the skill just passes the env through.
4. **Default window = 1 hour.** Accept `Nm` / `Nh` in `$ARGUMENTS`.
5. **Window ends at the last log entry, not at `now`.** Compute `end = latest_log_ts`, `start = end - window`. State the resolved range in the report header. If no log entries exist in the last 24h, the agent falls back to `now - window → now` and says so.
6. **Silent log group = RED, not GREEN.** Empty result is not the same as "no errors".
7. **A non-empty DLQ is never GREEN.** A *growing* `elasticsearch_ingestion_dlq` (new messages sent during the window) = RED; static DLQ residue = YELLOW. The agent reports all four queue depths even when zero.

## Instructions

### Step 1 (main thread): Resolve env + window

Parse `$ARGUMENTS` (lowercased):

- `staging` → env = `staging`
- `prod` / `production` → env = `production`
- `Nm` / `Nh` (e.g. `30m`, `2h`) → window (default `1h`)

If neither env token is present, call `AskUserQuestion` once with options `[staging, production]`. There is no sensible default.

### Step 2 (main thread): Spawn the background subagent

Call the `Agent` tool with:

- `subagent_type: ingestion-inspector`
- `run_in_background: true`
- `description`: `Check ingestion health ({env}, last {window})`
- `prompt`: `Run check-ingestion mode for env={env}, window={window}.`

The `ingestion-inspector` agent's system prompt already covers the file reads, the full query plan (logs + ECS metrics + the four SQS-queue metrics), the MCP picker, and the verdict rules — you don't need to repeat them. The agent will return the formatted report plus one verdict sentence.

After spawning, send one short message: `Kicked off background ingestion check ({env}, last {window}) — I'll relay the report when it lands.` Then end the turn.

### Step 3 (main thread, on subagent completion): Relay the report

When the harness notifies you the background subagent has finished, relay its return message **verbatim**. Don't reformat or summarize. If the user then asks a follow-up ("why is it RED?" or "now check the other env"), you can dig deeper or spawn a second subagent for the other env.

## Troubleshooting

- **CloudWatch MCP scoped to the wrong account:** the `es-ingestion-consumer` log group lives in the search-infra account, which the env MCP often can't reach (`ResourceNotFoundException` / `UnrecognizedClientException`, or `describe_log_groups` shows only unrelated groups). The subagent falls back to the AWS CLI via `nine` and proceeds — it should only report `unreachable` if **both** the MCP and the `nine` CLI fail. A group the MCP can't see is NOT the same as an idle consumer.
- **No log group found:** see Step 2 in the subagent prompt — don't guess. The subagent tries the CLI fallback before concluding the group doesn't exist.
- **Empty time window:** zero log lines = RED (consumer is silent) — but only after the CLI fallback confirms the group is genuinely empty, not just MCP-invisible. Don't report GREEN just because there were "no errors".
- **SQS metrics empty or sparse:** `AWS/SQS` publishes at ≤5-min granularity, so short windows (`<15m`) can show few/no datapoints — not the same as an empty queue. The subagent confirms with a live `aws sqs get-queue-attributes` snapshot (also the cross-account fallback) before calling any queue empty.
- **Subagent returns an error:** relay it verbatim; don't retry from the main thread.
