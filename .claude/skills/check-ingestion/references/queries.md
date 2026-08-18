# Fetching — the SigNoz query plan

Fetching only: scope is [scoping.md](scoping.md), verdict + report are [visualisation.md](visualisation.md). Resolve
the tier first — every `<bucket>` and probe lookback comes from [scoping.md § Period tiers](scoping.md#3-period-tiers).
Every **log** call: `service = "es_ingestion_consumer"`, filter prefixed `deployment.environment = '<env>' AND …`,
`start`/`end` = the resolved window in **epoch ms**. Every **metric** call: same `start`/`end`,
`requestType = "scalar"`, `spaceAggregation = "max"`. Fire them all in parallel — one message, many tool calls.
**Naming trap:** logs use `service.name = es_ingestion_consumer` (underscores), metrics `ServiceName =
es-ingestion-consumer` (hyphens) — one service, two conventions. Env splits by `deployment.environment` on logs,
`cloud.account.id` on metrics (staging `422697756335`, prod `120164740782`).

**Window anchoring.** `signoz_search_logs`, env filter only, `timeRange = <tier probe lookback>`, `limit = 1`; then
`end = rows[0].timestamp` (ns → ms), `start = end - window`. Zero rows within the lookback ⇒ fall back to
`[now - window, now]`, say so, verdict RED. **Report the anchor gap** when `now - end` exceeds one bucket — a healthy fortnight that stopped four days ago otherwise reads like one still running.

## Log queries

`signoz_aggregate_logs` / `aggregation = "count"` unless noted; each fragment appends to the env prefix, and
`attribute.event` is first-class parsed (no `@message like /…/` regex fallback needed).

| # | Filter fragment | groupBy | Yields |
|---|---|---|---|
| a1 | `(severity_text = 'ERROR' OR body CONTAINS 'Traceback' OR body CONTAINS 'Exception')` | `<bucket>` | error rate + peak |
| a2 | *same as a1* — `signoz_search_logs`, `limit = 20`, sort desc | — | 1 representative line |
| b | `attribute.event IN ('consumed events from queue', 'finished processing batch')` | `attribute.event` | success markers |
| c | `(body CONTAINS 'OOMKilled' OR body CONTAINS 'exit code' OR body CONTAINS 'consume_messages starting' OR body CONTAINS 'consumer started')` — `signoz_search_logs`, `limit = 20` | — | restarts |
| d1 | `attribute.event = 'reused embeddings at chunk level'` — `sum` over `attribute.reused` | `attribute.model` | reuse numerator |
| d2 | *same as d1* — `sum` over `attribute.total` | `attribute.model` | reuse denominator |
| d3 | `attribute.event = 'inferring embeddings'` | `attribute.model, attribute.reason` | test/experiment re-infers |
| g | `attribute.event = 'document missing embeddings; inferring then writing back'` · `orderBy count() desc` · `limit 10` | `attribute.document_uuid`, `<bucket>` | loop suspects |

- **a — errors.** A `limit = 50` search silently truncates over long tiers, so the count comes from the aggregate.
  Compute **rate** = `total ÷ window hours` and **peak** = highest bucket as errors/hour (a 6h bucket of 30 errors is
  5/h, not 30) — a trickle and one outage share a total but not a verdict. For a2 on `24h`+, take the line from the
  **peak bucket**, not the newest.
- **d — reuse ratio.** `sum(reused) / sum(total) × 100` per model, from `__infer_with_chunk_reuse` in `src/externals/elasticsearch.py`. Framing → [visualisation.md](visualisation.md#signal-framing).
- **g — loop suspects.** Threshold on hits **per hour**, never per window: over `2w` a doc republished daily reaches
  14 window-wide hits with nothing wrong. Per UUID, `peak` = highest bucket as hits/h — **≥5 RED**, **3–4 YELLOW**,
  **≤2** omit. On `24h`+ report the window-wide total beside the peak: peak proves the loop, total sizes it.

## Metric queries

`signoz_query_metrics`, filtered by `cloud.account.id = '<acct>'`. Clusters: staging `staging-fargate-eu-west-1` ·
prod `prod-fargate-eu-west-1`. Queues: `elasticsearch_ingestion-queue`, `..._prioritized-queue`, `..._backfill-queue`, `elasticsearch_ingestion_dlq`.

| Metric | Extra filter | reduceTo | Reads |
|---|---|---|---|
| `aws_ECS_ContainerInsights_RunningTaskCount_max` | `ServiceName = 'es-ingestion-consumer' AND ClusterName = '<cluster>'` | `last` | running tasks |
| `aws_ECS_ContainerInsights_DesiredTaskCount_max` | *same* | `last` | desired tasks |
| `aws_SQS_ApproximateNumberOfMessagesVisible_max` | `QueueName IN (<the four>)` · `groupBy ["QueueName"]` | `last` (+ `max`) | backlog |
| `aws_SQS_ApproximateAgeOfOldestMessage_max` | *same* | `last` (+ `max`) | staleness (seconds) |
| `aws_SQS_NumberOfMessagesSent_sum` | `QueueName = 'elasticsearch_ingestion_dlq'` | `sum` · `timeAggregation = "sum"` | DLQ growth |

`running < desired` ⇒ RED. Oldest-age past ~2h = flag; ~10 min is normal (601s visibility timeout). DLQ sent `> 0` ⇒
growing ⇒ RED; `= 0` with `Visible > 0` ⇒ static residue ⇒ YELLOW. **On `24h`+ run the two queue gauges twice —
`reduceTo = "last"` and `"max"`** — reporting `{last} (peak {max})`: a fortnight reduced to one trailing value hides
the trend it was chosen to reveal, since a queue that peaked at 40,000 on Tuesday and drained by Friday reads exactly
like one that never moved. When `max` exceeds ~10× `last`, name when it hit. At `1h`, `last` alone.

**Metric lag is ≤5 min.** To confirm "empty right now?", one live call with **literal** args (no `${VAR}`):
```
nine aws exec -a <staging|production> --role <power-access|ddep-team-chat-retrieval> -- aws sqs get-queue-attributes \
  --region eu-west-1 --queue-url https://sqs.eu-west-1.amazonaws.com/<acct>/<queue-name> \
  --attribute-names ApproximateNumberOfMessages ApproximateNumberOfMessagesNotVisible
```
