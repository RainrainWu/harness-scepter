---
name: es-otel-instrumentor-service-map
description: "search-infra-connector keeps `ElasticsearchInstrumentor().instrument()` even on ES-client 9.x — its spans feed SigNoz's service map (Elasticsearch as a dependency node); the native OTel in the 9.x client doesn't produce equivalent service-map data. Do not treat it as a redundant/legacy trace to remove."
metadata: 
  node_type: memory
  type: reference
  originSessionId: 4a60fdbd-6f85-46b3-920a-9124c867d1d8
  modified: 2026-08-14T21:08:14.112Z
---

`externals/telemetry.py::TelKitGateway.__init__` calls both `BotocoreInstrumentor().instrument()` and `ElasticsearchInstrumentor().instrument()` (from `opentelemetry-instrumentation-elasticsearch`). The Elasticsearch client version is 9.1.1, which has its own native OTel — on the surface the contrib instrumentor looks redundant or superseded.

It isn't. The contrib instrumentor emits the ES-request spans SigNoz consumes to draw Elasticsearch as a dependency node on its **service map**. The 9.x client's native OTel does not produce the equivalent tagging the service map relies on.

**How to apply:** treat `ElasticsearchInstrumentor().instrument()` and the `opentelemetry-instrumentation-elasticsearch` dependency as load-bearing. Do not propose removing them as a "redundant trace" cleanup. When adding new manual spans around ES calls, do so *on top of* the instrumentor — the manual spans become parents that group the auto-emitted ES CLIENT spans, keeping the service map intact.
