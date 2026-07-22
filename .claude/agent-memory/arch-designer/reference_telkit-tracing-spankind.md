---
name: telkit-tracing-spankind
description: nf-telkit's tracing helpers cannot set OTel SpanKind (always INTERNAL); relevant for SigNoz service-map work across 9fin services
metadata:
  type: reference
  repo: search-infra-connector
---

nf-telkit (9fin's shared OTel wrapper, pkg `nf-telkit`, index `ninefin-prod-repo`) exposes `initialise()`, `create_counter`/`increment_counter`, and the trace helpers `add_span` (decorator) and `start_new_span` (context manager). Both trace helpers call `tracer.start_as_current_span(name)` with **no `kind` argument**, so every telkit span is `SpanKind.INTERNAL`. telkit provides **no CONSUMER/SERVER/PRODUCER/CLIENT helper and no queue-worker decorator**.

To emit a non-INTERNAL span (e.g. a `CONSUMER` span so a service renders as a node in the SigNoz service map), bypass telkit and use the raw OTel tracer directly: `trace.get_tracer(name).start_as_current_span(name, kind=SpanKind.CONSUMER, attributes=...)`.

Related gotcha: the `elasticsearch` 9.x Python client has **native** OTel support (`elasticsearch/_otel.py`) that also hard-codes INTERNAL and gives no kind override — the contrib `opentelemetry-instrumentation-elasticsearch` package is superseded for 8.13+ clients and does not target 9.x. AWS SDK (boto3/botocore) calls are **not** instrumented unless `opentelemetry-instrumentation-botocore` is added explicitly; telkit does not pull it in transitively.

**Why:** telkit is 9fin-wide; this limitation recurs for any service that needs SigNoz service-map nodes/edges rather than just flat traces.
**How to apply:** when asked to make a 9fin service appear in the SigNoz service map, don't reach for telkit's span helpers — plan a raw-OTel CONSUMER wrapper plus (optionally) botocore auto-instrumentation for outgoing AWS edges. See [[es-user-role-registration-checklist]] neighbours in this repo's memory set.
