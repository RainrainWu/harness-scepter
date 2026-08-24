---
name: ingestion-health
description: Check whether the `es-ingestion-consumer` ECS service in `search-infra-connector` is healthy by inspecting recent logs and the depth/age of the four ingestion SQS queues (standard, prioritized, backfill, and DLQ) in one chosen environment (staging or production), over one chosen period, optionally narrowed to one or more ingestion schemes (multi-select) — asks for all three up front. Four periods: 1 hour (is it healthy right now), 24 hours (did it survive the day), 72 hours (weekend / long-run check), and 2 weeks (trend + slow leaks). Error thresholds scale with the period, and a window-independent burst rule catches spikes a long-window average would hide. Also flags anomalous terminations — `OOMKilled` and non-zero exits, which nothing else surfaces because ECS silently replaces the killed task. Three things are deliberately ignored as non-actionable: benign deploy restarts, task counts (the service autoscales), and repeated document UUIDs (a backfill reprocesses by design). All reads go through the SigNoz MCP (logs + CloudWatch-streamed AWS metrics) — no CloudWatch MCP, no shell wrapper. Delegates the queries to a background subagent, which returns data rather than prose, then renders the result as a designed HTML artifact — four sections: verdict hero, errors-per-bucket chart carrying the anomalous-termination count, queue depths, throughput and reuse — rather than chat tables — terse instrument-panel copy, one sentence per takeaway. Triggers when the user runs `/ingestion-health`, or asks something like "is ingestion still working", "is the consumer healthy", "are SQS messages being processed", "is the ingestion DLQ filling up", "is the queue backing up", "how has ingestion looked this week", "any ingestion errors over the weekend", "show me the last 24 hours of ingestion".
allowed-tools:
  - Agent
  - AskUserQuestion
  - Skill
  - Artifact
  - Write
  - Read
metadata:
  author: Rain Wu (rain@9fin.com)
  version: 7.1.0
  category: ops
  tags: [observability, signoz, ecs, sqs, search-infra-connector]
---

# Ingestion Health

Answer "is `es-ingestion-consumer` still ingesting fine?" for **one** env over **one** period, as a **published
HTML artifact**. Read-only, all through the **SigNoz MCP** (one MCP, both envs). Service:
`terraform/document_ingestion_infra/aws_ecs.tf`, logs `SERVICE_NAME=es_ingestion_consumer`. **Logs and queues are
read together** — a quiet log window is healthy idle *or* a stalled consumer, and only the queues disambiguate;
**task counts and per-UUID repeats aren't read at all**, since the service autoscales and a backfill reprocesses
by design.

## Critical rules

1. **An artifact, not chat tables** — chat gets the URL, the verdict sentence and any agent error verbatim; the
   agent returns **data** ([verdict.md § 3](references/verdict.md#3-hand-off-shape)).
2. **This session never queries** — it scopes, delegates, renders, publishes.
3. **One env, one period, one scheme set, no silent default** — [scoping.md](references/scoping.md) owns the
   pre-parse, the `AskUserQuestion` call, the four tiers and the seven schemes.
4. **Scheme narrows `errors` only** ([scoping.md § 4](references/scoping.md#4-what-scheme-narrows--and-what-it-cannot))
   — every other section carries a `service-wide` badge while a filter is active.
5. **The window ends at the last log entry, not `now`** — else a consumer quiet for 30 minutes falsely flags RED;
   the probe's lookback scales with the tier.
6. **Silent logs are RED, not GREEN** — an empty result is not "no errors". A non-empty DLQ is never GREEN
   (growing RED, static residue YELLOW), and all four depths are always reported.
7. **Rates plus a burst rule, never raw counts**; one anomalous termination is YELLOW, two RED — four signals and
   their bands in [verdict.md](references/verdict.md).
8. **Terse and non-repeating** — one sentence per takeaway and per empty state, each figure in one section only,
   fixed slot order ([layout.md § 1](references/layout.md#1-house-style)); in chat as much as on the page.

## Step 1 — Scope the run

Resolve **env**, **period** and **scheme** per [scoping.md](references/scoping.md) — token table, snap-to-tier
rule, the single `AskUserQuestion` call (three questions, scheme `multiSelect`), tier table, scheme list,
renderable caveats. Skip the question when `$ARGUMENTS` answers all three.

## Step 2 — Delegate to `ingestion-inspector`, in the background

One `Agent` call — `subagent_type: ingestion-inspector`, `run_in_background: true`, `description`:
`Check ingestion health ({env}, last {window})`, `prompt`: `Run ingestion-health mode for env={env},
window={window}, schemes={schemes|all}. Use the SigNoz MCP per ingestion-health/references/queries.md — honour the
tier's probe lookback and bucket from references/scoping.md; apply the thresholds in references/verdict.md and
return its § 3 JSON section blocks — data only, no rendered report.`

Its prompt covers the file reads, query plan and verdict rules — don't repeat them. Send one line —
`Kicked off background ingestion check ({env}, last {window}) — I'll relay the artifact when it lands.` — and
**end the turn**. Don't poll; the completion notification brings you back.

## Step 3 — Build and publish

**Load `artifact-design` and `dataviz`** (both mandatory — sections chart, and `dataviz` owns palette validation
and the semantic GREEN/YELLOW/RED mapping). Compose per
[layout.md](references/layout.md), a **layout contract**: numbered
tile slots, fixed column, row and block order, a stated rule for every drop. Two runs of the same tier must diff
cleanly — invent nothing it omits, never reorder a slot because this window was quiet, and render a section with an
`error` key carrying that error rather than dropping it.

`Write` to the scratchpad, publish with `Artifact` (`favicon: 🩺`, short noun-phrase `<title>`, one-sentence
`description`). **Same env + tier + scheme set reuses the path and republishes to the same URL**; any differing
takes a new one. Chat gets the URL and the verdict sentence, then offer — never run — a wider tier · the other
env · a dig into a RED signal · a section's raw JSON.

## Troubleshooting

[troubleshooting.md](references/troubleshooting.md) — a log-ship gap mistaken for a dead consumer, the
underscore/hyphen service-name split, the `prod` vs `production` env value, aggregate timeouts, the 16 MB publish
cap, and subagent errors. Read it when a query returns nothing or a publish is rejected.
