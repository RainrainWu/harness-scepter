---
name: sqs-message-attributes
description: SQS message-attribute conventions in the type-agnostic ingestion path — shape, parsing, error-routing blast radius, and why any attribute-based override is dead on live bucket traffic.
metadata:
  type: reference
  repo: search-infra-connector
---

- **Attribute shape**: single-value `String`, read as `message_attributes.get(NAME, {}).get("StringValue")`. Names live in `config.py` as `EVENT_INGESTION_ATTRIBUTE_*`. `MessageAttributeNames=["All"]` is already requested, so no boto change is needed to see a new attribute.
- **Attribute → typed value**: parse via `field_validator(mode="before")` on `EventIngestionTypeAgnosticDoc` (established pattern: `parse_dual_index`). Native pydantic enum coercion handles single-token enum attributes; write a custom validator only for a different raw shape (comma-separated lists, empty-string handling).
- **Validation-error routing** in `sqs.py.consume_msgs` — choose deliberately, by blast radius:
  - `SourceRecognitionError` → **re-raised**, aborts the whole poll batch.
  - `ValueError` / `pydantic.ValidationError` → **caught per-message**, drops just that one.
  - For optional attributes where a typo should be recoverable, prefer `ValidationError`. Reserve `SourceRecognitionError` for cases the batch genuinely can't proceed past — and weigh it hard for anything an upstream producer can trigger.

## Any attribute-based override is dead on the live path

Real S3→EventBridge→SQS events **cannot carry SQS attributes**. An empty `message_attributes: {}` in a Sentry frame is the signature of a genuine bucket event, not a bug — EventBridge injects nothing and there's no Lambda or Pipe transformer in between.

So attribute-driven config only reaches the consumer via a producer that explicitly sets them (backfill, `populate_msgs`, an external service), and `populate_msgs` doesn't set any by default. Designing a fix as "set the `ingest_scheme` attribute" therefore works for backfill and silently fails for live traffic. Reach for the event body instead — `S3BucketDetail` in `domain/event_bridge.py` already models bucket and key.

See [[private-bucket-scheme-resolution]] and [[ingestion-schemes]].
