---
name: check-ingestion
description: Check whether the `es-ingestion-consumer` ECS service in `search-infra-connector` is healthy by inspecting recent logs, ECS task metrics, and the depth/age of the four ingestion SQS queues (standard, prioritized, backfill, and DLQ) in one chosen environment (staging or production) over one chosen period — asks for both up front. Four snapshot periods: 1 hour (is it healthy right now), 24 hours (did it survive the day), 72 hours (weekend / long-run check), and 2 weeks (trend + slow leaks). Error, loop, and restart thresholds scale with the period, and a window-independent burst rule catches spikes a long-window average would hide. All reads go through the SigNoz MCP (logs + CloudWatch-streamed AWS metrics) — no CloudWatch MCP, no shell wrapper. Delegates the queries to a background subagent and relays the health report when it completes. Triggers when the user runs `/check-ingestion`, or asks something like "is ingestion still working", "is the consumer healthy", "are SQS messages being processed", "is the ingestion DLQ filling up", "is the queue backing up", "how has ingestion looked this week", "any ingestion errors over the weekend", "show me the last 24 hours of ingestion".
allowed-tools:
  - Agent
  - AskUserQuestion
metadata:
  author: Rain Wu (rain@9fin.com)
  version: 6.1.0
  category: ops
  tags: [observability, signoz, ecs, sqs, search-infra-connector]
---

# Check Ingestion

Answer "is `es-ingestion-consumer` still ingesting fine?" for **one** environment over **one** period, as one short
health report. Read-only throughout, everything through the **SigNoz MCP** — one MCP, both envs.

Three signal families are read together, because none is conclusive alone: **logs** (errors, success markers,
embedding reuse, loop suspects), **ECS task metrics** (running vs. desired), and the **depth and age of the four
ingestion SQS queues**. A quiet log window is healthy idle *or* a stalled consumer — only the queues disambiguate. A
growing DLQ means messages are failing repeatedly; a climbing backlog with rising oldest-message age means the
consumer can't keep up even when the logs look clean. Target service is defined in
`search-infra-connector/terraform/document_ingestion_infra/aws_ecs.tf` (Terraform local `es-ingestion-consumer`;
runtime `SERVICE_NAME=es_ingestion_consumer`; entrypoint `src/entrypoint.py consume_messages`).

## Critical rules

1. **This session never queries** — it scopes, delegates, and relays. Every read belongs to the subagent.
2. **One env, one period, no silent default** — resolved per [scoping.md](references/scoping.md), which owns the
   `$ARGUMENTS` pre-parse, the `AskUserQuestion` call, and the four tiers.
3. **Four periods, no free-form window.** `1h` · `24h` · `72h` · `2w`, each a **tier** carrying its own probe lookback,
   bucket, and threshold arithmetic. Anything else snaps to the nearest and the report says so.
4. **The window ends at the last log entry, not at `now`.** A consumer quiet for 30 minutes has zero activity in
   `now - 1h → now` and would falsely flag RED; walking back stays meaningful for idle services, and the probe's own
   lookback scales with the tier.
5. **Silent logs = RED, not GREEN.** An empty result is not "no errors".
6. **A non-empty DLQ is never GREEN.** Growing (`NumberOfMessagesSent > 0`) = RED, static residue = YELLOW. All
   four queue depths are reported even at zero.
7. **Thresholds are rates plus a burst rule, never raw counts** — a count calibrated at 1h is meaningless at 2w; arithmetic in [visualisation.md](references/visualisation.md#rates-and-bursts-never-raw-counts).

## Step 1 — Scope the run

Resolve **env** and **period** per [scoping.md](references/scoping.md) — it owns the token table, the snap-to-tier
rule, the `AskUserQuestion` call, the tier table, and the caveats that must be stated rather than skipped. Skip the
question when `$ARGUMENTS` already answers both.

## Step 2 — Delegate to `ingestion-inspector`, in the background

One `Agent` call — `subagent_type: ingestion-inspector`, `run_in_background: true`, `description`:
`Check ingestion health ({env}, last {window})`, `prompt`: `Run check-ingestion mode for env={env}, window={window}.
Use the SigNoz MCP per check-ingestion/references/queries.md — honour the {window} tier's probe lookback and bucket
from references/scoping.md; apply the rate + burst thresholds and render per references/visualisation.md.`

The agent's system prompt already covers the file reads, query plan, and verdict rules — don't repeat them. Then send
one line — `Kicked off background ingestion check ({env}, last {window}) — I'll relay the report when it lands.` —
and **end the turn**. Don't poll; the completion notification brings you back.

## Step 3 — Relay the report

Relay the agent's return **verbatim** — it is already rendered to the contract in
[visualisation.md](references/visualisation.md). Don't reformat, re-rank, summarize, or recompute its verdict. Then
offer, never run unprompted: a wider tier · the other env · a dig into any RED signal.

## Troubleshooting

Query-side failures live in [queries.md](references/queries.md), scope-side in
[scoping.md § Edge cases](references/scoping.md#5-edge-cases).

- **SigNoz empty but ECS metrics show tasks running.** The OTel gateway may be down — cross-check
  `RunningTaskCount` and the queue series. Tasks running + queues draining ⇒ flag `log-ship gap suspected`; don't call
  the consumer degraded.
- **`service.name` returns no data.** Logs use underscores (`es_ingestion_consumer`), metrics use hyphens
  (`ServiceName = es-ingestion-consumer`). Two conventions, one service.
- **A `72h`/`2w` aggregate times out.** Don't drop the signal or narrow the window — re-run one bucket coarser
  (1h → 6h → 24h) and name the degraded granularity. Rate survives; only burst loses resolution.
- **Subagent errors** — relay verbatim; don't retry from the main thread.
