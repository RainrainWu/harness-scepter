---
name: chat-retrieval-openinference-metadata-dual-write
description: chat-retrieval's chat_trace_context() writes trace attribution twice on purpose — as a single JSON `metadata` context-var for OpenInference child spans, and as separate dotted `metadata.<key>` attributes on the manually-created root span. Not a collision.
metadata:
  type: reference
  repo: chat-retrieval
---

In `chat/src/chat/core/telemetry.py`, `using_attributes(metadata={...})` (openinference
`instrumentation/_attributes.py`) only sets a context var read by **instrumented** span-creation
code (e.g. the OpenAI Agents instrumentor); it serialises the whole dict to one span attribute
literally named `"metadata"` (`SpanAttributes.METADATA == "metadata"`, confirmed by reading
`openinference/semconv/trace/__init__.py` in the synced venv). It is picked up by **child** spans
created inside the `with using_attributes(...)` block.

The root span here is a raw `tracer.start_as_current_span(...)` call, not instrumented — context
vars from `using_attributes` never attach to it. That's why the function *also* calls
`span.set_attribute("metadata.<key>", ...)` directly for each field (tenant_id/agent_id/
template_id/context) — dotted keys, one per field, flattened onto the root span only.

So a root span carries `metadata.tenant_id`, `metadata.agent_id`, `metadata.template_id` (three
separate string attributes); its children carry one `metadata` attribute holding the JSON-dumped
dict of the same fields. No overwrite, no double-counting — verified against
`chat/tests/unit/core/test_telemetry.py::test_agent_attribution_on_root_span_and_propagated_to_children`,
which asserts both shapes in the same test. Any new field added to this function's attribution
should follow the same dual-write shape unless there's a reason to diverge — check both the root
span's dotted attributes and `get_attributes_from_context()`'s `metadata` key when reviewing an
addition here.
