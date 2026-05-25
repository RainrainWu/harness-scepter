# CloudWatch query reference — check-ingestion

The four Logs Insights queries and the ECS metric spec, by purpose. Fire all five per env in parallel (single message, multiple tool calls).

`execute_log_insights_query` is async — capture each `queryId` and call `get_logs_insight_query_results` to fetch. Poll with a short backoff; 15-minute windows usually return fast.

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
