---
name: sqs-message-attributes
description: How SQS message attributes are wired into the type-agnostic ingestion path in search-infra-connector — attribute conventions, parsing, error routing
metadata:
  type: reference
  repo: search-infra-connector
---

Durable conventions for SQS message attributes in the `es-ingestion-consumer` service:

- **Attribute shape**: single-value `String`, read as `message_attributes.get(NAME, {}).get("StringValue")`. Attribute names live in `config.py` as constants `EVENT_INGESTION_ATTRIBUTE_*`. `MessageAttributeNames=["All"]` is already requested in the receive call — no boto tweak needed to see new attributes.
- **Attribute → typed value**: parse via `field_validator(mode="before")` on `EventIngestionTypeAgnosticDoc` in `domain/event.py` (established pattern: `parse_dual_index`). Native pydantic enum coercion handles single-token enum attributes without a custom validator — write one only when the raw shape differs (comma-separated lists, empty-string handling, non-string types).
- **Validation-error routing** (`externals/sqs.py.consume_msgs`):
  - `SourceRecognitionError` → **re-raised**, aborts the whole poll batch.
  - `ValueError` / `pydantic.ValidationError` → **caught per-message** (`continue`), drops just that message; visibility timeout returns it → DLQ.
  - Choose the exception type deliberately based on desired blast radius. For optional attributes (typos should be recoverable), prefer `ValidationError`. For scheme-recognition (the batch can't be fixed without redeploy), `SourceRecognitionError`.
- **Producer coupling**: real S3/EventBridge events **cannot carry SQS attributes**. Attribute-driven config only reaches the consumer via a producer that explicitly sets them — backfill / `populate_msgs` / an external service. `populate_msgs` does not set attributes by default; if a new attribute needs live traffic, its producer path must be updated too.

## Corollary: any attribute-based override is dead on the live path

Confirmed by DOCS-1171. An empty `message_attributes: {}` in a Sentry frame is the signature of a **genuine bucket event**, not a bug — EventBridge→SQS injects nothing, and there is no Lambda/Pipe transformer in between. So designing a fix as "set the `ingest_scheme` attribute" only ever works for the populate/backfill producer and silently fails for live traffic. Reach for the event body (bucket name, key) instead — `S3BucketDetail` in `domain/event_bridge.py` already models it.

Weigh the blast radius before choosing `SourceRecognitionError` over a per-message drop for anything an upstream producer can trigger — it aborts the whole poll batch, not just the offending message. See [[private-bucket-scheme-resolution]].

See also [[ingestion-schemes]] for how `IngestionScheme` is resolved from the S3 key.
