---
name: chat-retrieval-openinference-metadata-dual-write
description: chat-retrieval's chat_trace_context() must write each trace attribute twice — OpenInference using_attributes() reaches only instrumented child spans, never the raw root span — so a field added to only one channel silently vanishes from half the trace.
metadata:
  type: reference
  repo: chat-retrieval
---

In `chat/src/chat/core/telemetry.py`, `using_attributes(...)` only sets a **context var** read by
*instrumented* span-creation code (e.g. the OpenAI Agents instrumentor); its `metadata=` dict is
serialised to one child-span attribute literally named `"metadata"`. The root span is a raw
`tracer.start_as_current_span(...)`, so nothing from `using_attributes` attaches to it — the
in-code comment says "both are required".

Shape on `main` (2026-10-12): the root span gets explicit `session.id`, `user.id`, `input.value`,
`metadata.context` (JSON string), `agent.id` plus the `execution_attributes` dict
(`agent.execution_backend`, `agentcore.runtime.arn`, `service.version`, `run_mode`). Children get
`session_id`/`user_id` and one `metadata` JSON blob holding execution attributes, `template_id`,
`team`, `tenant_id` and structured `context`. A third channel, `_using_execution_context(...)`,
carries Langfuse enrichment. So `tenant_id`/`template_id`/`team` are **child-only** today — deliberate
or not, check before assuming the root carries them.

**How to apply:** when a diff adds or moves an attribution field, check every channel it should
reach (root `set_attribute`, `using_attributes` metadata, enrichment dict). A field present in only
one is the failure mode, and it is silent.
