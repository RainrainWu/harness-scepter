---
name: sqs-message-attributes
description: SQS message-attribute conventions in search-infra-connector's type-agnostic ingestion path, which attributes live traffic actually carries now that producers self-publish, and the two error-routing choices with their blast radius.
metadata:
  type: reference
  repo: search-infra-connector
---

- **Shape**: single-value `String`, read as `message_attributes.get(NAME, {}).get("StringValue")`.
  Names live in `config.py` as `EVENT_INGESTION_ATTRIBUTE_*`. `MessageAttributeNames=["All"]` is
  already requested, so no boto change is needed to see a new attribute.
- **Attribute → typed value**: `field_validator(mode="before")` on `EventIngestionTypeAgnosticDoc`
  (established pattern: `parse_dual_index`). Native pydantic enum coercion handles single-token enum
  attributes; write a custom validator only for a different raw shape.
- **Validation-error routing** in `sqs.py.consume_msgs` — choose by blast radius:
  `SourceRecognitionError` is **re-raised** and aborts the whole poll batch; `json.JSONDecodeError` /
  `ValueError` / `KeyError` / `pydantic.ValidationError` are **caught per-message** and drop just that
  one. For optional attributes where a typo should be recoverable, prefer `ValidationError`. Reserve
  `SourceRecognitionError` for cases the batch genuinely can't proceed past, and weigh it hard for
  anything an upstream producer can trigger.

**Live traffic now carries attributes — but only what the producer sets.** Since RTV-1377 every
message is producer-sent (see [[sic-ingestion-queue-wire-contract]]). document-extraction's
`publish_ingestion_event` always sets `traffic_source=ad_hoc` and optionally `ingest_object`; it never
sets `ingest_scheme`, `dual_index` or `partial_update`. SIC's own re-publishes
(`__encode_ingest_attributes` / `__encode_traffic_attributes`) carry `dual_index`, `partial_update`,
`ingest_object`, `traffic_source` and `traffic_reason` forward. So an attribute-driven design works
on the live path only if the producer function is changed too — a two-repo change.
