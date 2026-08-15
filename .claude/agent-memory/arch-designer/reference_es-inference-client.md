---
name: es-inference-client
description: Elasticsearch python-client semantics that bite on inference calls in search-infra-connector — timeout knobs, retry scope, and the ApiError/TransportError split. Verified against elasticsearch==9.1.1.
metadata:
  type: reference
  repo: search-infra-connector
---

Hard-won client behaviour for `inference.inference` / `ml.infer_trained_model`. All verified empirically against the pinned `elasticsearch==9.1.1` / `elastic_transport`, not read from docs.

## Two different timeouts

- `timeout="180s"` passed to an API method is the **Elasticsearch server-side** query param (how long ES waits). It does NOT bound the HTTP read.
- The transport read timeout is `request_timeout`. If unset it defaults to elastic_transport's **10s**, which surfaces as `ReadTimeoutError(read timeout=9.999...)` under elevated ES ML latency. Root cause of DOCS-1136.
- In 8.x/9.x `request_timeout` is **not** accepted as a direct method kwarg — it moved to `.options(request_timeout=N)`. Exception: `helpers.bulk(...)` still takes it directly.
- Set both when you mean it: `.options(request_timeout=N)` for the client, `timeout=f"{N}s"` for the server.

## `retry_on_status` only sees the OUTER status

`retry_on_status` is evaluated against the outer transport HTTP status. EIS commonly wraps an upstream failure in an outer **400 `status_exception`** whose real code (502 / 429 / …) appears only in the message text. So a wrapped 502 or 429 is **never** retried in-process no matter what `retry_on_status` lists.

Do NOT try to recover it by parsing the message — those strings are non-deterministic and a regex over them was explicitly rejected in review (DOCS-1156). Let the wrapped failure fall through to whatever round/batch-level tolerance the caller has.

## `ApiError` and `TransportError` are SIBLINGS, not parent/child

Both derive straight from `Exception`; neither subclasses the other. `ConnectionTimeout` and `ConnectionError` are `TransportError` subclasses.

Consequence, and it is easy to get wrong: **`except ApiError` does not catch timeouts or connection errors.** A hung request that exhausts its retries raises `ConnectionTimeout`, sails past an `ApiError` handler, and escapes the whole call stack — skipping any partial-progress persistence the handler was there to guarantee. Catch `(ApiError, TransportError)` when the intent is "tolerate a failed call".

`TransportError` has no `.status_code`; `ApiError` does. Use `getattr(e, "status_code", None)` in shared logging.

`from elasticsearch import TransportError` is byte-identical to `elastic_transport.TransportError` — import it alongside `ApiError` from the same module.

## Retry attempt arithmetic

- `.options(max_retries=N)` fully **overrides** the client-construction default.
- `retry_on_timeout=True` (set at client construction) only makes a `ConnectionTimeout` retry-*eligible*; it adds no attempts beyond `max_retries`.
- `Transport.perform_request` loops `for attempt in range(max_retries + 1)` with **no sleep between attempts**.
- So worst case per call = `request_timeout × (max_retries + 1)`, exactly — safe to use in capacity arithmetic. See [[ingestion-schemes]] for where that bound is consumed.

## Why this matters

Any wall-clock budget derived from these values is load-bearing and silently breakable: change `request_timeout`, `max_retries`, or a batch size and the derived bound moves with no test to catch it. Prefer deriving caps from the config over hardcoding them, and assert the invariant at config load.
