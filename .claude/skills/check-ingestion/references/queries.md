# CloudWatch query reference — check-ingestion

The four Logs Insights queries plus two CloudWatch metric specs (ECS tasks + SQS queues), by purpose. Fire all six per env in parallel (single message, multiple tool calls).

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

## (d) Embedding reuse vs re-inference

The consumer emits one of three structured lines per document from `src/externals/elasticsearch.py` (`update_document_embedding_type_agnostic`):

- `"text identical: reusing existing embeddings"` — cache HIT (text_hash unchanged, embeddings copied from the existing ES doc)
- `"text changed: inferring embeddings"` — cache MISS (text differs, fresh inference)
- `"experiment/test scheme: inferring embeddings"` — experimental / test ingestion, always re-infers

```
fields @timestamp, event
| filter event in ["text identical: reusing existing embeddings", "text changed: inferring embeddings", "experiment/test scheme: inferring embeddings"]
| stats count() as n by event
```

Health framing → see `output.md` ("Embedding reuse health framing"). If `event` isn't indexed in older deploys, fall back to `@message like /text identical:/` / `@message like /text changed:/`.

## (e) ECS task metrics

`get_metric_data` from `ECS/ContainerInsights`:

- `RunningTaskCount` — dimensions `ServiceName=es-ingestion-consumer`, `ClusterName={env-cluster}` — average over window
- `DesiredTaskCount` — same dimensions
- (Optional) `CpuUtilized` / `MemoryUtilized` — only mention if >90%

Cluster names typically follow the env (`platform-v2-staging` / `platform-v2-prod` or similar). If unsure, request the metric **without** `ClusterName` — CloudWatch returns per-cluster series, and you can pick the one whose tasks are non-zero.

## (f) SQS queue depth, age, and dead-letters

`get_metric_data` from `AWS/SQS`, dimension `QueueName=<name>`, over the **same `[start, end]` window** as the log queries. The three names are exact CloudWatch dimensions (`search-infra-connector/terraform/aws_sqs.tf`; note `_dlq` has no `-queue` suffix):

| queue | role | healthy state |
| --- | --- | --- |
| `elasticsearch_ingestion_prioritized-queue` | drained first (zero-wait poll) | near-empty |
| `elasticsearch_ingestion-queue` | standard, polled once prioritized is empty | low / draining |
| `elasticsearch_ingestion_dlq` | dead-letter for both, after `maxReceiveCount=3` | **empty** — any depth = messages failed 3× |

Pull the **series** (not a single point), Stat `Maximum`, period 300:

- `ApproximateNumberOfMessagesVisible` — backlog waiting; is it climbing or draining?
- `ApproximateAgeOfOldestMessage` (s) — staleness, the sharpest "consumer is behind" signal. Up to ~10 min is normal (601s visibility timeout); sustained past ~15 min is a flag.
- DLQ only: `NumberOfMessagesSent` (Stat `Sum`) — **> 0 = active dead-lettering in the window**, worse than static residue.

SQS publishes at ≤5-min granularity, so short windows (`<15m`) can look sparse — that's **not** "empty". Confirm current depth with a live snapshot (also the cross-account fallback when the MCP can't reach `AWS/SQS` — same `nine` wrapper + roles as above):

```bash
nine aws exec -a <env> --role <role> -- aws sqs get-queue-url --queue-name <name> --region eu-west-1
nine aws exec -a <env> --role <role> -- aws sqs get-queue-attributes --queue-url <url> --region eu-west-1 \
  --attribute-names ApproximateNumberOfMessages ApproximateNumberOfMessagesNotVisible
```

`get-queue-attributes` is a live count (no lag) — authoritative for "is the DLQ empty right now?". Note the transport in the header, same as the log queries.
