---
name: check-ingestion
description: Check whether the `es-ingestion-consumer` ECS service in `search-infra-connector` is healthy by inspecting recent logs, ECS task metrics, and the depth/age of the four ingestion SQS queues (standard, prioritized, backfill, and DLQ) in one chosen environment (staging or production — asks first). All reads go through the SigNoz MCP (logs + CloudWatch-streamed AWS metrics) — no CloudWatch MCP, no shell wrapper. Delegates the queries to a background subagent and relays the health report when it completes. Triggers when the user runs `/check-ingestion`, or asks something like "is ingestion still working", "is the consumer healthy", "are SQS messages being processed", "is the ingestion DLQ filling up", "is the queue backing up".
allowed-tools:
  - Agent
  - AskUserQuestion
metadata:
  author: Rain Wu (rain@9fin.com)
  version: 5.0.0
  category: ops
  tags: [observability, signoz, ecs, sqs, search-infra-connector]
---

# Check Ingestion

## Purpose

Answer "is `es-ingestion-consumer` still ingesting fine?" for **one** environment by inspecting the final 1-hour slice of application logs (anchored at the most recent log entry, not at `now`), ECS task metrics, and the depth/age of the four ingestion SQS queues (`elasticsearch_ingestion-queue`, `elasticsearch_ingestion_prioritized-queue`, `elasticsearch_ingestion_backfill-queue`, `elasticsearch_ingestion_dlq`), then producing one short health report.

All queries go through the **SigNoz MCP** — the consumer's structured logs ship via the OTel gateway with `service.name = 'es_ingestion_consumer'`, and the CloudWatch metric stream carries `aws_ECS_ContainerInsights_*` and `aws_SQS_*` under the same tenant. One MCP, both envs (`deployment.environment` / `cloud.account.id` split them). Read-only — no writes, no AWS state changes.

Why the queues matter: a quiet log window can be healthy idle *or* a stalled consumer — the queues disambiguate. A growing DLQ means messages are failing repeatedly; a climbing backlog with rising oldest-message age means the consumer can't keep up, even when logs look clean.

Why anchor at the last log: a consumer that went quiet 30 minutes ago has zero activity in `now - 1h → now`, which would falsely flag RED. Walking back from the last log gives a meaningful window even for idle / paused services.

Target service: ECS consumer defined in `~/Repositories/9fin/search-infra-connector/terraform/document_ingestion_infra/aws_ecs.tf` (Terraform local: `es-ingestion-consumer`; runtime `SERVICE_NAME=es_ingestion_consumer`; entrypoint `src/entrypoint.py consume_messages`). Logs via structlog → OTel gateway → SigNoz; ECS + SQS metrics via CloudWatch Metric Stream → SigNoz.

## Critical rules

1. **Delegate to the `ingestion-inspector` agent.** Main thread resolves the env, spawns `ingestion-inspector` (ingestion-consumer mode) with `run_in_background: true`, then ends its turn. The agent runs the SigNoz MCP calls (logs + ECS task metrics + the four SQS-queue metrics); the main thread relays the report when the agent completes.
2. **Ask for env first.** Run against **one** env per invocation — never both. If `$ARGUMENTS` doesn't name an env, call `AskUserQuestion` once. There is no sensible default.
3. **All log/metric reads via SigNoz MCP.** The agent uses `signoz_search_logs`, `signoz_aggregate_logs`, and `signoz_query_metrics`. **One** optional `nine aws exec -- aws sqs get-queue-attributes` call is allowed for a live queue-depth snapshot when the SigNoz metric's ≤5-min lag matters (see `references/queries.md` §f). No other shell.
4. **Default window = 1 hour.** Accept `Nm` / `Nh` in `$ARGUMENTS`.
5. **Window ends at the last log entry, not at `now`.** Compute `end = latest_log_ts`, `start = end - window`. State the resolved range in the report header. If no log entries exist in the last 24h, the agent falls back to `now - window → now` and says so — verdict RED by definition.
6. **Silent logs = RED, not GREEN.** Empty result is not the same as "no errors".
7. **A non-empty DLQ is never GREEN.** A *growing* `elasticsearch_ingestion_dlq` (`NumberOfMessagesSent > 0` in the window) = RED; static DLQ residue = YELLOW. The agent reports all four queue depths even when zero.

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
- `prompt`: `Run check-ingestion mode for env={env}, window={window}. Use the SigNoz MCP for logs and metrics per check-ingestion/references/queries.md; render per check-ingestion/references/output.md.`

The `ingestion-inspector` agent's system prompt already covers the file reads, the SigNoz query plan (logs + ECS metrics + the four SQS-queue metrics), and the verdict rules — you don't need to repeat them.

After spawning, send one short message: `Kicked off background ingestion check ({env}, last {window}) — I'll relay the report when it lands.` Then end the turn.

### Step 3 (main thread, on subagent completion): Relay the report

When the harness notifies you the background subagent has finished, relay its return message **verbatim**. Don't reformat or summarize. If the user then asks a follow-up ("why is it RED?" or "now check the other env"), you can dig deeper or spawn a second subagent for the other env.

## Troubleshooting

- **SigNoz empty for the window but ECS metrics show tasks running.** The OTel gateway may be down. Don't jump to RED — cross-check `aws_ECS_ContainerInsights_RunningTaskCount_max` and the SQS queue depth series. If tasks are still running and queues are draining, the consumer is fine and the log-ship path is what's broken. Flag it as `log-ship gap suspected`, don't call the consumer degraded.
- **`service.name` returns no data on the log signal.** Case matters — SigNoz stores `es_ingestion_consumer` with **underscores**, distinct from the ECS metric attribute `ServiceName = 'es-ingestion-consumer'` (hyphens). See `references/queries.md` field-naming quick reference.
- **SigNoz SQS metric shows 0 but the queue might just be lagged.** SigNoz metrics arrive at ≤5-min granularity. Use the optional live snapshot in `references/queries.md` §f — one `nine aws exec -- aws sqs get-queue-attributes` call with literal args.
- **Subagent returns an error:** relay it verbatim; don't retry from the main thread.
