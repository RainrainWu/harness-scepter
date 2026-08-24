---
name: es-inference-client
description: Elasticsearch python-client semantics that bite on inference calls — the two timeouts, retry_on_status scope, and the ApiError/TransportError sibling split. Verified empirically against the pinned elasticsearch==9.1.1.
metadata:
  type: reference
  repo: search-infra-connector
---

All verified against the installed source, not docs.

## Two different timeouts

- `timeout="180s"` on an API method is the **server-side** query param. It does not bound the HTTP read.
- The transport read timeout is `request_timeout`, defaulting to elastic_transport's **10s** if unset — which surfaces as `ReadTimeoutError(read timeout=9.999…)` under elevated ES ML latency.
- In 8.x/9.x `request_timeout` is not a direct method kwarg; it moved to `.options(request_timeout=N)`. Exception: `helpers.bulk(...)` still takes it directly, which is why bulk sites don't use `.options()`.
- `.options(...)` returns a new client sharing the transport — per-call scoped, never leaks.

## `retry_on_status` only sees the OUTER status

It is evaluated against the outer transport HTTP status. EIS commonly wraps an upstream failure in an outer **400 `status_exception`** whose real code (502, 429, …) appears only in the message text, so a wrapped 502 is **never** retried in-process regardless of what `retry_on_status` lists.

Do not recover this by parsing the message — those strings are non-deterministic and a regex over them was explicitly rejected in review. Let it fall through to the caller's round/batch tolerance.

## `ApiError` and `TransportError` are SIBLINGS

Both derive straight from `Exception`; neither subclasses the other. `ConnectionTimeout` and `ConnectionError` are `TransportError` subclasses.

**So `except ApiError` does not catch timeouts or connection errors.** A hung request that exhausts its retries raises `ConnectionTimeout`, sails past an `ApiError` handler and escapes the call stack — skipping any partial-progress persistence that handler existed to guarantee. Catch `(ApiError, TransportError)` when the intent is "tolerate a failed call".

`TransportError` has no `.status_code`; `ApiError` does — use `getattr(e, "status_code", None)` in shared logging. `from elasticsearch import TransportError` is byte-identical to `elastic_transport.TransportError`.

## Retry attempt arithmetic

`.options(max_retries=N)` fully overrides the construction default. `retry_on_timeout=True` only makes a `ConnectionTimeout` retry-*eligible*; it adds no attempts. `Transport.perform_request` loops `for attempt in range(max_retries + 1)` with **no sleep between attempts**. So worst case per call is exactly `request_timeout × (max_retries + 1)` — safe for capacity arithmetic, and load-bearing: change any input and the bound moves with no test to catch it. Derive caps from config rather than hardcoding, and assert the invariant at config load.
