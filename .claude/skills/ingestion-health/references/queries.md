# Fetching — the SigNoz query plan

Fetching only: scope is [scoping.md](scoping.md), judging and output shape are [verdict.md](verdict.md). Resolve
the tier first — every `<bucket>` and probe lookback comes from [scoping.md § 2](scoping.md#2-period-tiers).
**Return data, not prose:** every query feeds a field in the JSON blocks of
[verdict.md § 3](verdict.md#3-hand-off-shape). Never hand back a formatted report.

Every **log** call: `service = "es_ingestion_consumer"`, filter prefixed `deployment.environment = '<env>' AND …`,
`start`/`end` = the resolved window in **epoch ms**. Every **metric** call: same `start`/`end`, `requestType =
"scalar"`, `spaceAggregation = "max"`. Fire them all in parallel — one message, many tool calls. **Naming trap:**
logs use underscores (`service.name = es_ingestion_consumer`), metrics hyphens (`ServiceName =
es-ingestion-consumer`); env splits by `deployment.environment` on logs, `cloud.account.id` on metrics (staging
`422697756335`, prod `120164740782`).

**Window anchoring.** `signoz_search_logs`, env filter only, `timeRange = <tier probe lookback>`, `limit = 1`;
then `end = rows[0].timestamp` (ns → ms), `start = end - window`. Zero rows within the lookback ⇒ fall back to
`[now - window, now]`, say so, verdict RED. Report the anchor gap when `now - end` exceeds one bucket.

## Log queries — `signoz_aggregate_logs` / `aggregation = "count"` unless noted

| # | Filter fragment | groupBy | Yields |
|---|---|---|---|
| a1 | `(severity_text = 'ERROR' OR body CONTAINS 'Traceback' OR body CONTAINS 'Exception')` `<scheme filter>` | `<bucket>`, `attribute.scheme` | error rate + peak |
| a2 | *same as a1* — `signoz_search_logs`, `limit = 20`, sort desc | — | 1 representative line |
| b | `attribute.event IN ('consumed events from queue', 'finished processing batch')` | `attribute.event` | success markers |
| c | `(body CONTAINS 'OOMKilled' OR body CONTAINS 'exit code')` — `signoz_search_logs`, `limit = 20`, sort desc | — | anomalous terminations |
| d1 | `attribute.event = 'reused embeddings at chunk level'` — `sum` over `attribute.reused` | `attribute.model` | reuse numerator |
| d2 | *same as d1* — `sum` over `attribute.total` | `attribute.model` | reuse denominator |
| d3 | `attribute.event = 'inferring embeddings'` | `attribute.model, attribute.reason` | test/experiment re-infers |

- **a — errors.** Count from the aggregate; a `limit = 50` search silently truncates on long tiers. **rate** =
  `total ÷ window hours`, **peak** = highest bucket as errors/hour (a 6h bucket of 30 is 5/h). For a2 on `24h`+
  take the line from the **peak bucket**, not the newest. **Return the whole series, zeros included.** **The scheme
  filter applies to a1 and a2 only** — append `AND attribute.scheme IN (…)`, group a1 by `attribute.scheme`, count
  scheme-less errors as `unattributed` ([scoping.md § 4](scoping.md#4-what-scheme-narrows--and-what-it-cannot)).
- **c — anomalous terminations.** Classify each hit as `OOMKilled` or `exit code N`, drop `exit code 0`, report the
  count and newest timestamp. Zero rows ⇒ *none observed in logs*, not "no crashes" — a stopped-reason that never
  reached the log stream is invisible to a body search.
- **d — reuse ratio.** `sum(reused) / sum(total) × 100` per model, from `__infer_with_chunk_reuse`.

**Never add a query for the three excluded signals** — deploy restarts, task counts, per-UUID repeats; each flags
healthy operation as a finding ([verdict.md § 2](verdict.md#2-the-four-signals) names them).

## Metric queries

`signoz_query_metrics`, filtered by `cloud.account.id = '<acct>'`. Queues: `elasticsearch_ingestion-queue`,
`..._prioritized-queue`, `..._backfill-queue`, `elasticsearch_ingestion_dlq`.

| Metric | Extra filter | reduceTo | Reads |
|---|---|---|---|
| `aws_SQS_ApproximateNumberOfMessagesVisible_max` | `QueueName IN (<the four>)` · `groupBy ["QueueName"]` | `last` (+ `max`) | backlog |
| `aws_SQS_ApproximateAgeOfOldestMessage_max` | *same* | `last` (+ `max`) | staleness (seconds) |
| `aws_SQS_NumberOfMessagesSent_sum` | `QueueName = 'elasticsearch_ingestion_dlq'` | `sum` · `timeAggregation = "sum"` | DLQ growth |

Oldest-age past ~2h = flag; ~10 min is normal (601s visibility timeout). DLQ sent `> 0` ⇒ growing ⇒ RED; `= 0`
with `Visible > 0` ⇒ static residue ⇒ YELLOW. **On `24h`+ run the two queue gauges twice (`reduceTo = "last"` and
`"max"`)** reporting `{last} (peak {max})`, else a queue that peaked at 40,000 on Tuesday and drained by Friday
reads like one that never moved; when `max` exceeds ~10× `last`, name when it hit. At `1h`, `last` alone.

**Metric lag is ≤5 min.** To confirm "empty right now?", one live call with **literal** args (no `${VAR}`):
```
nine aws exec -a <staging|production> --role <power-access|ddep-team-chat-retrieval> -- aws sqs \
  get-queue-attributes --region eu-west-1 --queue-url https://sqs.eu-west-1.amazonaws.com/<acct>/<queue> \
  --attribute-names ApproximateNumberOfMessages ApproximateNumberOfMessagesNotVisible
```
