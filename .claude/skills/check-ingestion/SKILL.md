---
name: check-ingestion
description: Check whether the `es-ingestion-consumer` ECS service in `search-infra-connector` is healthy by inspecting recent CloudWatch logs and ECS task metrics in both staging and prod. Delegates the queries to a background subagent and relays the health report when it completes. Triggers when the user runs `/check-ingestion`, or asks something like "is ingestion still working", "is the consumer healthy", "are SQS messages being processed".
allowed-tools:
  - Agent
  - Bash(date:*)
  - mcp__cloudwatch-workloads-prod__describe_log_groups
  - mcp__cloudwatch-workloads-prod__execute_log_insights_query
  - mcp__cloudwatch-workloads-prod__get_logs_insight_query_results
  - mcp__cloudwatch-workloads-prod__get_metric_data
  - mcp__cloudwatch-workloads-staging__describe_log_groups
  - mcp__cloudwatch-workloads-staging__execute_log_insights_query
  - mcp__cloudwatch-workloads-staging__get_logs_insight_query_results
  - mcp__cloudwatch-workloads-staging__get_metric_data
metadata:
  author: Rain Wu (rain@9fin.com)
  version: 3.0.0
  category: ops
  tags: [observability, cloudwatch, ecs, search-infra-connector]
---

# Check Ingestion

## Purpose

Answer "is `es-ingestion-consumer` still ingesting fine?" by inspecting the last 15 minutes of CloudWatch logs and ECS task metrics in **both staging and prod**, then producing one short health report. Read-only — no writes, no AWS state changes, no files created.

Target service: ECS consumer defined in `~/Repositories/9fin/search-infra-connector/terraform/document_ingestion_infra/aws_ecs.tf` (Terraform local: `es-ingestion-consumer`; runtime `SERVICE_NAME=es_ingestion_consumer`; entrypoint `src/entrypoint.py consume_messages`). Logs via `awslogs`; ECS task metrics in `ECS/ContainerInsights`.

## Critical rules

1. **Delegate the queries to the `ingestion-inspector` agent.** Main thread parses args, spawns `ingestion-inspector` (ingestion-consumer mode) with `run_in_background: true`, then ends its turn. The agent runs the 5 CloudWatch queries per env; the main thread relays the report when the agent completes.
2. **Default to both envs, in parallel.** Restrict to one only if `$ARGUMENTS` says so.
3. **Default window = 15 minutes.** Accept `Nm` / `Nh` in `$ARGUMENTS`.
4. **Do not call `AskUserQuestion`** — defaults are sensible; the user invoked the skill for a fast answer.
5. **Silent log group = RED, not GREEN.** Empty result is not the same as "no errors".

## Instructions

### Step 1 (main thread): Parse args

Parse `$ARGUMENTS`:

- `staging` / `prod` → restrict to that env (both if neither is given)
- `Nm` / `Nh` (e.g. `30m`, `1h`) → window (default `15m`)

### Step 2 (main thread): Spawn the background subagent

Call the `Agent` tool with:

- `subagent_type: ingestion-inspector`
- `run_in_background: true`
- `description`: `Check ingestion health ({envs}, last {window})`
- `prompt`: `Run check-ingestion mode for envs=[{envs}], window={window}.`

The `ingestion-inspector` agent's system prompt already covers the file reads, the 5-query plan, and the verdict rules — you don't need to repeat them. The agent will return the formatted per-env report plus one overall verdict sentence.

After spawning, send one short message: `Kicked off background ingestion check ({envs}, last {window}) — I'll relay the report when it lands.` Then end the turn.

### Step 3 (main thread, on subagent completion): Relay the report

When the harness notifies you the background subagent has finished, relay its return message **verbatim**. Don't reformat or summarize. If the user then asks a follow-up ("why is prod RED?"), you can dig deeper in the main thread or spawn a second subagent.

## Troubleshooting

- **MCP not connected for an env:** the subagent should report `{env}: unreachable (cloudwatch-workloads-{env} MCP not connected)` and continue with the other env.
- **No log group found:** see Step 2 in the subagent prompt — don't guess.
- **Empty time window:** zero log lines = RED (consumer is silent). Don't report GREEN just because there were "no errors".
- **Subagent returns an error:** relay it verbatim; don't retry from the main thread.
