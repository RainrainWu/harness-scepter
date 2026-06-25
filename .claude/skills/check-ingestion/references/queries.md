# CloudWatch query reference — check-ingestion

The five Logs Insights queries plus two CloudWatch metric specs (ECS tasks + SQS queues), by purpose. Fire all seven per env in parallel (single message, multiple tool calls). SQS covers four queues: prioritized, standard, backfill, and DLQ.

`execute_log_insights_query` is async — capture each `queryId` and call `get_logs_insight_query_results` to fetch. Poll with a short backoff; 15-minute windows usually return fast.

## Cross-account fallback — when the MCP is pointed at the wrong account

The `es-ingestion-consumer` log group lives in the search-infra account, which the env-matched CloudWatch MCP often **cannot** reach. Symptom: `describe_log_groups` returns only unrelated groups (landing pages, Sagemaker, …) with no `es-ingestion-consumer` match, or the query throws `ResourceNotFoundException` / `UnrecognizedClientException`.

When that happens, **don't call RED and stop** — a group the MCP can't see is not the same as an idle consumer. Re-run the same reads via the AWS CLI through `nine`. Substitute `<role>` by env: `power-access` for **staging**, `ddep-team-chat-retrieval` for **production** (`power-access` is invalid in the prod account):

```bash
# discover the group
nine aws exec -a <staging|production> --role <role> -- \
  aws logs describe-log-groups --log-group-name-prefix <prefix> --region eu-west-1 --output json

# run each Insights query (times are epoch SECONDS for start-query)
nine aws exec -a <env> --role <role> -- \
  aws logs start-query --log-group-name <group> \
    --start-time <start_epoch_s> --end-time <end_epoch_s> \
    --query-string '<one of the queries below>' --region eu-west-1
nine aws exec -a <env> --role <role> -- \
  aws logs get-query-results --query-id <id> --region eu-west-1

# ECS metrics
nine aws exec -a <env> --role <role> -- \
  aws cloudwatch get-metric-data --metric-data-queries file://… --start-time <iso> --end-time <iso> --region eu-west-1
```

The query strings and verdict rules are unchanged — only the transport. State which transport you used in the report header. Report unreachable only if **both** the MCP and the `nine` CLI fail.

## (a) Errors and exceptions

```
fields @timestamp, level, event, exception, @message
| filter level = "error" or @message like /Traceback/ or @message like /Exception/
| sort @timestamp desc
| limit 50
```

## (b) Success markers

The consumer uses structlog JSON; the meaningful "still working" lines are emitted from `src/entrypoint.py` and `src/use_cases/ingestion.py`:

```
fields @timestamp, event, count, source
| filter event in ["consumed events from queue", "finished processing batch"]
   or event like /indexed .* vectors/
| stats count() as n by event
```

If the structured `event` field isn't indexed (older deploys), fall back to `@message like /…/` using the same literals.

## (c) Restart / startup markers

Any line containing `consume_messages starting`, `consumer started`, `OOMKilled`, or `exit code` indicates a recent task restart:

```
fields @timestamp, @message
| filter @message like /consume_messages/ or @message like /OOMKilled/ or @message like /exit code/
| sort @timestamp desc
| limit 20
```

## (d) Embedding inference events — model usage and reuse ratio

The consumer (`src/externals/elasticsearch.py`, `infer_type_agnostic_documents`) takes two paths:

**Normal production path** (`__infer_with_chunk_reuse`) — fires for every non-test/non-experiment document. Looks up existing chunk embeddings by `text_hash`, infers only the unmatched chunks, and always emits:

```python
logger.info(
    "reused embeddings at chunk level",
    document_uuid=..., model=inference_model.value,
    reused=<chunks reused from index>,
    total=<total chunks in document>,
)
# reused == total  → all chunks cached, no inference needed
# reused == 0      → new document, full inference
# 0 < reused < total → partial reuse (some chunks changed)
```

**Test/experiment path** — fires only when `scheme.is_test or scheme.is_experiment`. Always re-infers every chunk and emits:

```python
logger.info("inferring embeddings", document_uuid=..., model=inference_model.value, reason="test" | "experiment")
```

**Primary queries — reuse ratio (from `reused` / `total` fields):**

```
fields @timestamp, event, model, reused, total
| filter event = "reused embeddings at chunk level"
| stats sum(reused) as chunks_reused, sum(total) as chunks_total by model
| sort chunks_total desc
```

**Test/experiment re-inference events (should be rare on prod):**

```
fields @timestamp, event, model, reason
| filter event = "inferring embeddings"
| stats count() as n by model, reason
| sort n desc
```

**`@message` fallback** (when the `event` field is not indexed in older deploys):

```
fields @timestamp, @message
| filter @message like /reused embeddings at chunk level/
| parse @message /"reused": (?<reused>\d+)/
| parse @message /"total": (?<total>\d+)/
| parse @message /"model": "(?<model>[^"]+)"/
| stats sum(reused) as chunks_reused, sum(total) as chunks_total by model
| sort chunks_total desc
```

Reuse ratio: `chunks_reused / chunks_total × 100`. A ratio near 100% is healthy steady-state. Health framing → see `output.md` ("Embedding reuse health framing").

## (e) ECS task metrics

`get_metric_data` from `ECS/ContainerInsights`:

- `RunningTaskCount` — dimensions `ServiceName=es-ingestion-consumer`, `ClusterName={env-cluster}` — average over window
- `DesiredTaskCount` — same dimensions
- (Optional) `CpuUtilized` / `MemoryUtilized` — only mention if >90%

Cluster names typically follow the env (`platform-v2-staging` / `platform-v2-prod` or similar). If unsure, request the metric **without** `ClusterName` — CloudWatch returns per-cluster series, and you can pick the one whose tasks are non-zero.

## (f) SQS queue depth, age, and dead-letters

`get_metric_data` from `AWS/SQS`, dimension `QueueName=<name>`, over the **same `[start, end]` window** as the log queries. The four names are exact CloudWatch dimensions (`search-infra-connector/terraform/aws_sqs.tf`; note `_dlq` has no `-queue` suffix):

| queue | role | healthy state |
| --- | --- | --- |
| `elasticsearch_ingestion_prioritized-queue` | drained first (zero-wait poll) | near-empty |
| `elasticsearch_ingestion-queue` | standard, polled once prioritized is empty | low / draining |
| `elasticsearch_ingestion_backfill-queue` | backfill jobs, lowest priority; same DLQ as the others | near-empty outside backfill runs; depth expected during active backfills |
| `elasticsearch_ingestion_dlq` | dead-letter for all three, after `maxReceiveCount=3` | **empty** — any depth = messages failed 3× |

Pull the **series** (not a single point), Stat `Maximum`, period 300:

- `ApproximateNumberOfMessagesVisible` — backlog waiting; is it climbing or draining?
- `ApproximateAgeOfOldestMessage` (s) — staleness, the sharpest "consumer is behind" signal. Up to ~10 min is normal (601s visibility timeout); sustained past ~2 hours is a flag.
- DLQ only: `NumberOfMessagesSent` (Stat `Sum`) — **> 0 = active dead-lettering in the window**, worse than static residue.

SQS publishes at ≤5-min granularity, so short windows (`<15m`) can look sparse — that's **not** "empty". Confirm current depth with a live snapshot (also the cross-account fallback when the MCP can't reach `AWS/SQS` — same `nine` wrapper + roles as above):

```bash
nine aws exec -a <env> --role <role> -- aws sqs get-queue-url --queue-name <name> --region eu-west-1
nine aws exec -a <env> --role <role> -- aws sqs get-queue-attributes --queue-url <url> --region eu-west-1 \
  --attribute-names ApproximateNumberOfMessages ApproximateNumberOfMessagesNotVisible
```

`get-queue-attributes` is a live count (no lag) — authoritative for "is the DLQ empty right now?". Note the transport in the header, same as the log queries.

## (g) Repeated document UUID detection (infinite-loop check)

A healthy consumer processes each document UUID at most once or twice per window (once for inference + write-back, once for indexing). A UUID appearing ≥ 5 times in the **inference path** within the window is a strong signal of the infinite-loop bug (`__reuse_embeddings_from_index` writes back null embeddings, triggering a new S3 event on every pass).

```
fields @timestamp, document_uuid
| filter event = "document missing embeddings; inferring then writing back"
| stats count() as times by document_uuid
| sort times desc
| limit 10
```

Thresholds:
- `times ≥ 5` in the window → **RED** (confirmed loop — report the UUID and its count)
- `times = 3–4` → **YELLOW** (suspicious — report with note "monitor")
- `times ≤ 2` → clean (omit from report)

If the `event` field isn't indexed (older deploy), fall back to:

```
fields @timestamp, @message
| filter @message like /document missing embeddings; inferring then writing back/
| parse @message /\"document_uuid\": \"(?<document_uuid>[0-9a-f-]{36})\"/
| stats count() as times by document_uuid
| sort times desc
| limit 10
```

Report the top offending UUID + count in the `Loop suspects` row. If no UUID exceeds the threshold, write `none`.
