---
name: sic-error-classification-by-exception-class
description: search-infra-connector routes SQS retry purely by exception class (Transient vs Permanent IngestionError) and never by HTTP status, so making something non-retryable means splitting raise sites and trading a DLQ record for a silent drop.
metadata:
  type: reference
  repo: search-infra-connector
---

There is **no status-code classifier to edit.** The whole mechanism is `src/exceptions.py`
(`IngestionError` → `TransientIngestionError` / `PermanentIngestionError`, with `__init_subclass__`
*enforcing* that every concrete error picks one) plus `src/entrypoint.py` `process_event`, where
routing is **positional**: `except PermanentIngestionError` (log, return True → message deleted)
before `except IngestionError` (warn, return False → redrive). A bare `except Exception` also
redrives. `retryable` is a `ClassVar` documented as observability metadata only.

- Making any class of ES failure non-retryable requires raising a **different exception class** at
  the gateway raise site. Flipping `retryable` does nothing.
- Every ES gateway error is Transient (`DocumentInferenceError`, `DocumentIndexingError`,
  `DocumentDeletionError`, `SearchConfigurationError`, `DocumentRetrievalError`). Only
  `DocumentNotFoundError` and the S3/source/validation errors are Permanent.
- Redrive is **not** infinite: every queue in `terraform/aws_sqs.tf` sets `maxReceiveCount = 3`, so a
  transient failure costs 3 attempts and then lands in the DLQ. Reclassifying to Permanent trades
  that DLQ record for a silent drop with only a Sentry event — that is the real cost, not the retries.
- The nearest precedent for code-list-driven classification is `TAG_READ_SKIP_CODES` in `src/config.py`
  (S3 error codes meaning "gone, not unreachable"), not anything ES-side.

**How to apply:** when asked to "correct the categorisation" of an ES status code, plan a raise-site
split plus a new `PermanentIngestionError` subclass, and surface the DLQ-visibility trade-off.
