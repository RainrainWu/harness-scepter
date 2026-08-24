---
name: telkit-tracing
description: nf-telkit's tracing helpers cannot set OTel SpanKind (always INTERNAL) — the raw-OTel workaround, and the current instrumentation shape in search-infra-connector.
metadata:
  type: reference
  repo: search-infra-connector
---

## The limitation

nf-telkit (9fin's shared OTel wrapper, index `ninefin-prod-repo`) exposes `initialise()`, the counter helpers, and the trace helpers `add_span` / `start_new_span`. Both trace helpers call `tracer.start_as_current_span(name)` with **no `kind` argument**, so every telkit span is `SpanKind.INTERNAL`. There is no CONSUMER/SERVER/PRODUCER/CLIENT helper and no queue-worker decorator.

For a non-INTERNAL span — e.g. a CONSUMER span so a service renders as a node in the SigNoz service map — bypass telkit and use the raw tracer: `trace.get_tracer(name).start_as_current_span(name, kind=SpanKind.CONSUMER, attributes=...)`.

This recurs for any 9fin service that needs service-map nodes rather than flat traces.

## Related instrumentation gotchas

- **Elasticsearch 9.x** native OTel support (`elasticsearch/_otel.py`) also hard-codes INTERNAL with no override.
- **boto3/botocore** is not instrumented unless `opentelemetry-instrumentation-botocore` is added explicitly; telkit doesn't pull it in.

## Current shape in search-infra-connector

- OTel is fully encapsulated in `src/externals/telemetry.py::TelKitGateway`, a `SingletonBase` implementing the `TelemetryInstrumentator` port. `use_cases/` depends only on the port and never imports OTel.
- `instrument()` calls `telkit.initialise(traces=True, metrics=True)` plus `BotocoreInstrumentor()` (S3 CLIENT spans) and `ElasticsearchInstrumentor()`. **Keep the latter** — it was suspected redundant against the 9.x native `_otel.py` and is not; it's what populates the Elasticsearch node in the SigNoz service map.
- **House pattern** for a span visible to `use_cases`: add a `@contextmanager` method to the port, implement it in `TelKitGateway`, wrap the call site. Examples: `consume_message_span` (CONSUMER, per SQS message, opened in `entrypoint.process_event`) and `record_event_in_flight`.
- Do **not** put OTel imports into `externals/s3.py` or `externals/elasticsearch.py` — those gateways stay OTel-free and rely on auto-instrumentation.
- EIS embedding inference runs through the ES client, so it is ES-client traffic, not a separate HTTP client.
- Tests mock the port with `MagicMock(spec_set=TelemetryInstrumentator)`, which supplies `__enter__`/`__exit__` automatically, so new context-manager port methods need no test setup — only `TelKitGateway` must implement them to satisfy the ABC.
