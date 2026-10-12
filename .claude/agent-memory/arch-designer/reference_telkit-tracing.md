---
name: telkit-tracing
description: nf-telkit's tracing helpers cannot set OTel SpanKind (every telkit span is INTERNAL), so a service needing SigNoz service-map nodes must bypass telkit and use the raw tracer - plus the port-based house pattern in search-infra-connector.
metadata:
  type: reference
  repo: search-infra-connector
---

**The limitation.** nf-telkit (9fin's shared OTel wrapper) exposes `initialise()`, counter helpers,
and the trace helpers `add_span` / `start_new_span`. Both call `tracer.start_as_current_span(name)`
with **no `kind` argument**, so every telkit span is `SpanKind.INTERNAL`. There is no
CONSUMER/SERVER/PRODUCER/CLIENT helper and no queue-worker decorator. For a non-INTERNAL span — e.g.
a CONSUMER span so a service renders as a *node* in the SigNoz service map rather than a flat trace —
bypass telkit: `trace.get_tracer(name).start_as_current_span(name, kind=SpanKind.CONSUMER, …)`. This
recurs for any 9fin service that wants service-map nodes.

Related gotchas: Elasticsearch 9.x native OTel support also hard-codes INTERNAL with no override, and
boto3/botocore is not instrumented unless `opentelemetry-instrumentation-botocore` is added
explicitly — telkit doesn't pull it in.

**House pattern in search-infra-connector.** OTel is fully encapsulated in
`src/externals/telemetry.py::TelKitGateway`, a `SingletonBase` implementing the
`TelemetryInstrumentator` port; `use_cases/` depends only on the port and never imports OTel. To make
a span visible to `use_cases`, add a `@contextmanager` method to the port, implement it in
`TelKitGateway`, and wrap the call site (existing examples: `consume_message_span`,
`record_event_in_flight`). Do **not** put OTel imports into `externals/s3.py` or
`externals/elasticsearch.py` — those gateways stay OTel-free and rely on auto-instrumentation.

`instrument()` calls `telkit.initialise(traces=True, metrics=True)` plus `BotocoreInstrumentor()` and
`ElasticsearchInstrumentor()`. **Keep the latter** — it was suspected redundant against the 9.x native
`_otel.py` and is not; it is what populates the Elasticsearch node in the SigNoz service map. EIS
embedding inference runs through the ES client, so it is ES-client traffic, not separate HTTP.

Tests mock the port with `MagicMock(spec_set=TelemetryInstrumentator)`, which supplies
`__enter__`/`__exit__` automatically, so new context-manager port methods need no test setup — only
`TelKitGateway` must implement them to satisfy the ABC.
