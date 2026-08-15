---
name: telkit-tracing
description: nf-telkit's tracing helpers cannot set OTel SpanKind (always INTERNAL); workaround + current state in search-infra-connector
metadata:
  type: reference
  repo: search-infra-connector
---

## The limitation

nf-telkit (9fin's shared OTel wrapper, pkg `nf-telkit`, index `ninefin-prod-repo`) exposes `initialise()`, `create_counter`/`increment_counter`, and the trace helpers `add_span` (decorator) and `start_new_span` (context manager). Both trace helpers call `tracer.start_as_current_span(name)` with **no `kind` argument**, so every telkit span is `SpanKind.INTERNAL`. telkit provides **no CONSUMER/SERVER/PRODUCER/CLIENT helper and no queue-worker decorator**.

To emit a non-INTERNAL span (e.g. a `CONSUMER` span so a service renders as a node in the SigNoz service map), bypass telkit and use the raw OTel tracer directly:

```python
trace.get_tracer(name).start_as_current_span(name, kind=SpanKind.CONSUMER, attributes=...)
```

## Related instrumentation gotchas

- **Elasticsearch 9.x**: native OTel support (`elasticsearch/_otel.py`) also hard-codes INTERNAL and gives no kind override. The contrib `opentelemetry-instrumentation-elasticsearch` package is superseded for 8.13+ clients and does not target 9.x.
- **AWS SDK (boto3/botocore)**: NOT instrumented unless `opentelemetry-instrumentation-botocore` is added explicitly; telkit does not pull it in transitively.

## Current state in search-infra-connector (ES client 9.1.1)

- OTel is fully encapsulated in `src/externals/telemetry.py::TelKitGateway` — a `SingletonBase` implementing `TelemetryInstrumentator` (Port in `use_cases/behaviors.py`).
- `use_cases/` depends only on the abstract Port. It never imports OTel.
- `TelKitGateway.instrument()` calls `telkit.initialise(traces=True, metrics=True)` AND explicitly activates:
  - `BotocoreInstrumentor().instrument()` — S3 gets CLIENT spans.
  - `ElasticsearchInstrumentor().instrument()` — **keep it.** Previously suspected redundant against the 9.x native `_otel.py`; it is not. It is what populates the Elasticsearch node in the SigNoz service map. Do not remove it as dead code on ES-client 9.x.
- Manual spans bypass telkit and use `trace.get_tracer(...).start_as_current_span(name, kind=..., attributes=...)` on the gateway's private tracer — kind IS settable this way.
- **House pattern** for a span visible to `use_cases`: add a `@contextmanager` method to the `TelemetryInstrumentator` Port + implement in `TelKitGateway`, then wrap the call site in `use_cases/`. Examples: `consume_message_span` (CONSUMER, per SQS msg, opened in `entrypoint.process_event`) and `record_event_in_flight`.
- Do NOT put OTel/tracer imports into `externals/s3.py` or `externals/elasticsearch.py` — those gateways stay OTel-free and rely on auto-instrumentation.
- EIS embedding inference runs **through the ES client** (`__es_cli.inference.inference` / `.ml.infer_trained_model`), so it's ES-client traffic, not a separate HTTP client.
- Tests mock the Port with `MagicMock(spec_set=TelemetryInstrumentator)` — MagicMock supplies `__enter__`/`__exit__` automatically, so new context-manager Port methods work in tests without extra setup; only `TelKitGateway` must implement them to satisfy the ABC.

**Why this matters**: telkit is 9fin-wide; the SpanKind limitation recurs for any service that needs SigNoz service-map nodes/edges rather than just flat traces.

**How to apply**: when asked to make a 9fin service appear in the SigNoz service map, don't reach for telkit's span helpers — plan a raw-OTel CONSUMER wrapper plus (optionally) botocore auto-instrumentation for outgoing AWS edges.
