# SigNoz query reference — check-ingestion

The five log queries plus the ECS + SQS metric queries, all via **SigNoz MCP**. Fire the six log calls + two metric batches per env in parallel (single message, multiple tool calls). One optional live SQS depth snapshot via `nine aws exec` covers the ≤5-min SigNoz metric lag.

## Env → SigNoz filters

SigNoz is single-tenant — one MCP, all envs. Filter by resource:

| env | filter fragment |
|---|---|
| staging | `service.name = 'es_ingestion_consumer' AND deployment.environment = 'staging'` |
| production | `service.name = 'es_ingestion_consumer' AND deployment.environment = 'production'` |

Note: `service.name` uses **underscores** (`es_ingestion_consumer`), not the ECS service label (`es-ingestion-consumer`). Confirmed via `signoz_get_field_values`.

## Window anchoring — probe for latest log ts

Anchor the analysis window at the **most recent log entry**, not at `now`. A consumer that went quiet 30 minutes ago has zero activity in `[now-1h, now]` and would falsely flag RED.

```
signoz_search_logs
  service = "es_ingestion_consumer"
  filter  = "deployment.environment = '<env>'"
  timeRange = "24h"
  limit = 1
```

Take `rows[0].timestamp` (nanoseconds → convert to `end`). Then `start = end - window`. State the resolved range in the report header. If the probe returns zero rows in 24h, fall back to `[now - window, now]` and say so — verdict is RED by definition.

## (a) Errors and exceptions

```
signoz_search_logs
  service  = "es_ingestion_consumer"
  filter   = "deployment.environment = '<env>' AND (severity_text = 'ERROR' OR body CONTAINS 'Traceback' OR body CONTAINS 'Exception')"
  start    = <start_epoch_ms>
  end      = <end_epoch_ms>
  limit    = 50
```

Sort desc by timestamp; pull the top row for the "representative error line" in the report.

## (b) Success markers — count by event

```
signoz_aggregate_logs
  aggregation = "count"
  service     = "es_ingestion_consumer"
  filter      = "deployment.environment = '<env>' AND attribute.event IN ('consumed events from queue', 'finished processing batch')"
  groupBy     = "attribute.event"
  start       = <start_epoch_ms>
  end         = <end_epoch_ms>
```

`attribute.event` is a first-class parsed field — no `@message like /.../` regex fallback needed. If you also want the "indexed ... vectors" pattern, add a second call: `filter: "... AND body CONTAINS 'indexed'"` and count.

## (c) Restart / startup markers

```
signoz_search_logs
  service  = "es_ingestion_consumer"
  filter   = "deployment.environment = '<env>' AND (body CONTAINS 'OOMKilled' OR body CONTAINS 'exit code' OR body CONTAINS 'consume_messages starting' OR body CONTAINS 'consumer started')"
  start    = <start_epoch_ms>
  end      = <end_epoch_ms>
  limit    = 20
```

Any non-zero row count in the window ⇒ a recent restart. Take the earliest timestamp for the report.

## (d) Embedding inference — reuse ratio

`__infer_with_chunk_reuse` in `src/externals/elasticsearch.py` always emits `"reused embeddings at chunk level"` with numeric attributes `reused` and `total` per event. Two aggregate calls, one per numeric field:

```
signoz_aggregate_logs
  aggregation = "sum"
  aggregateOn = "attribute.reused"
  service     = "es_ingestion_consumer"
  filter      = "deployment.environment = '<env>' AND attribute.event = 'reused embeddings at chunk level'"
  groupBy     = "attribute.model"
  start       = <start_epoch_ms>
  end         = <end_epoch_ms>

signoz_aggregate_logs
  aggregation = "sum"
  aggregateOn = "attribute.total"
  service     = "es_ingestion_consumer"
  filter      = "deployment.environment = '<env>' AND attribute.event = 'reused embeddings at chunk level'"
  groupBy     = "attribute.model"
  start       = <start_epoch_ms>
  end         = <end_epoch_ms>
```

Reuse ratio per model: `sum(reused) / sum(total) × 100`. Report as `{model}: reuse X% (×R/T chunks reused)`.

Test/experiment re-inference events (should be rare on prod) — one call:

```
signoz_aggregate_logs
  aggregation = "count"
  service     = "es_ingestion_consumer"
  filter      = "deployment.environment = '<env>' AND attribute.event = 'inferring embeddings'"
  groupBy     = "attribute.model, attribute.reason"
  start       = <start_epoch_ms>
  end         = <end_epoch_ms>
```

Health framing → see `output.md` ("Embedding reuse health framing").

## (e) ECS task metrics — RunningTaskCount / DesiredTaskCount

CloudWatch → SigNoz stream. The metric already has `ServiceName` and `ClusterName` as attributes:

| env | `ClusterName` |
|---|---|
| staging | `staging-fargate-eu-west-1` |
| production | `prod-fargate-eu-west-1` |

```
signoz_query_metrics
  metricName        = "aws_ECS_ContainerInsights_RunningTaskCount_max"
  filter            = "ServiceName = 'es-ingestion-consumer' AND ClusterName = '<env-cluster>'"
  requestType       = "scalar"
  reduceTo          = "last"
  spaceAggregation  = "max"
  start             = <start_epoch_ms>
  end               = <end_epoch_ms>
```

Repeat for `aws_ECS_ContainerInsights_DesiredTaskCount_max`. `running < desired` ⇒ RED.

Note the metric attribute is `ServiceName` (**hyphenated**, `es-ingestion-consumer`), not the log's `service.name` (**underscored**). Two different conventions on the same service. Confirmed live.

## (f) SQS queue depth, age, and dead-letters

`aws_SQS_*` metrics stream to SigNoz via the CloudWatch Metric Stream. Dimension is `QueueName` (attribute).

**Backlog + oldest-age — batched over the four queues:**

```
signoz_query_metrics
  metricName        = "aws_SQS_ApproximateNumberOfMessagesVisible_max"
  filter            = "QueueName IN (
                        'elasticsearch_ingestion-queue',
                        'elasticsearch_ingestion_prioritized-queue',
                        'elasticsearch_ingestion_backfill-queue',
                        'elasticsearch_ingestion_dlq'
                      ) AND cloud.account.id = '<422697756335 | 120164740782>'"
  groupBy           = ["QueueName"]
  requestType       = "scalar"
  reduceTo          = "last"
  spaceAggregation  = "max"
  start             = <start_epoch_ms>
  end               = <end_epoch_ms>
```

Repeat with `metricName = "aws_SQS_ApproximateAgeOfOldestMessage_max"` for staleness (seconds). Oldest-age past ~2 hours = flag; up to ~10 min is normal (601s visibility timeout).

Env → account ID:
- staging → `422697756335`
- production → `120164740782`

**DLQ active dead-lettering (sum in window):**

```
signoz_query_metrics
  metricName        = "aws_SQS_NumberOfMessagesSent_sum"
  filter            = "QueueName = 'elasticsearch_ingestion_dlq' AND cloud.account.id = '<acct>'"
  requestType       = "scalar"
  reduceTo          = "sum"
  timeAggregation   = "sum"
  spaceAggregation  = "sum"
  start             = <start_epoch_ms>
  end               = <end_epoch_ms>
```

`> 0` = growing DLQ in the window ⇒ RED. `= 0` with `Visible > 0` ⇒ static residue ⇒ YELLOW.

**SigNoz metric lag.** CloudWatch → SigNoz metrics land at ≤5-min granularity. For an accurate "empty right now?" snapshot use the optional live check below; otherwise `reduceTo = last` is authoritative within ±5 min.

**Optional live SQS depth snapshot** (only when the SigNoz metric shows zero and you want to confirm not "just lagged" or the DLQ shows residue and you want to know if a new message just landed):

```
nine aws exec -a <staging|production> --role <role> -- \
  aws sqs get-queue-attributes \
    --queue-url https://sqs.eu-west-1.amazonaws.com/<acct>/<queue-name> \
    --attribute-names ApproximateNumberOfMessages ApproximateNumberOfMessagesNotVisible \
    --region eu-west-1
```

- staging role: `power-access`; account `422697756335`
- production role: `ddep-team-chat-retrieval`; account `120164740782`

The four queue URLs are stable (region + account + name); invoke with **literal** args — no `${VAR}` interpolation.

## (g) Repeated document UUID detection (infinite-loop check)

A UUID appearing ≥ 5 times in the inference-writeback path within the window is a strong signal of the bug where `__reuse_embeddings_from_index` writes back null embeddings, triggering a new S3 event on every pass.

```
signoz_aggregate_logs
  aggregation = "count"
  service     = "es_ingestion_consumer"
  filter      = "deployment.environment = '<env>' AND attribute.event = 'document missing embeddings; inferring then writing back'"
  groupBy     = "attribute.document_uuid"
  orderBy     = "count() desc"
  limit       = 10
  start       = <start_epoch_ms>
  end         = <end_epoch_ms>
```

Thresholds:
- `count ≥ 5` in the window → **RED** (confirmed loop — report the UUID + count)
- `count = 3–4` → **YELLOW** (suspicious — note "monitor")
- `count ≤ 2` → clean (omit from report)

Report the top offending UUID + count in the `Loop suspects` row. If no UUID exceeds the threshold, write `none`.

## Field naming — quick reference

| Attribute | Signal | Notes |
|---|---|---|
| `service.name` | logs (resource) | Underscored: `es_ingestion_consumer` |
| `deployment.environment` | logs (resource) | `staging` / `production` |
| `severity_text` | logs (intrinsic) | `INFO` / `ERROR` / … |
| `attribute.event` | logs | Structlog event key |
| `attribute.reused` / `attribute.total` / `attribute.model` | logs | Embedding-reuse fields (numeric except model) |
| `attribute.document_uuid` | logs | UUID of the doc being processed |
| `code.function.name` / `code.file.path` | logs (attribute) | Structlog code-location fields |
| `ServiceName` | metrics (attribute) | Hyphenated: `es-ingestion-consumer` |
| `ClusterName` | metrics (attribute) | `staging-fargate-eu-west-1` / `prod-fargate-eu-west-1` |
| `QueueName` | metrics (attribute) | Raw queue name |
| `cloud.account.id` | metrics (resource) | Env split for SQS/ECS metrics |
