---
name: es-inference-client
description: Elasticsearch python-client semantics that bite on inference calls - the two different timeouts, retry_on_status seeing only the outer status, the ApiError/TransportError sibling split, and the retry-attempt arithmetic.
metadata:
  type: reference
  repo: search-infra-connector
---

Verified against the installed source of the pinned `elasticsearch>=9.1.1`, not the docs.

**Two different timeouts.** `timeout="180s"` on an API method is the **server-side** query param and
does not bound the HTTP read. The transport read timeout is `request_timeout`, defaulting to
elastic_transport's **10s** — which surfaces as `ReadTimeoutError(read timeout=9.999…)` under elevated
ES ML latency. In 8.x/9.x it is not a direct method kwarg; it moved to `.options(request_timeout=N)`,
which returns a new client sharing the transport (per-call scoped, never leaks). Exception:
`helpers.bulk(...)` still takes it directly, which is why bulk sites don't use `.options()`.

**`retry_on_status` only sees the OUTER status.** EIS commonly wraps an upstream failure in an outer
**400 `status_exception`** whose real code (502, 429, …) appears only in the message text, so a wrapped
502 is never retried in-process regardless of what `retry_on_status` lists. Do not recover this by
parsing the message — those strings are non-deterministic and a regex over them was explicitly
rejected in review. Let it fall through to the caller's round/batch tolerance.

**`ApiError` and `TransportError` are SIBLINGS.** Both derive straight from `Exception`; neither
subclasses the other, and `ConnectionTimeout`/`ConnectionError` are `TransportError` subclasses. So
`except ApiError` does **not** catch timeouts or connection errors: a hung request that exhausts its
retries raises `ConnectionTimeout`, sails past an `ApiError` handler and escapes the call stack,
skipping any partial-progress persistence that handler existed to guarantee. Catch
`(ApiError, TransportError)` when the intent is "tolerate a failed call". `TransportError` has no
`.status_code`; use `getattr(e, "status_code", None)` in shared logging.

**Retry arithmetic.** `.options(max_retries=N)` fully overrides the construction default.
`retry_on_timeout=True` only makes a `ConnectionTimeout` retry-*eligible*; it adds no attempts.
`Transport.perform_request` loops `range(max_retries + 1)` with **no sleep between attempts**. Worst
case per call is exactly `request_timeout × (max_retries + 1)` — load-bearing for capacity arithmetic,
and no test catches it if an input moves. Derive caps from config and assert the invariant at load.
