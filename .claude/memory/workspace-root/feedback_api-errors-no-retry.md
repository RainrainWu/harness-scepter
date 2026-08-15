---
name: api-errors-no-retry
description: "When an API/tool error occurs, report it immediately — never retry silently"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 0ba3b0d7-a89e-413d-99f3-df7d59b76436
---

On any API or tool error, surface it to Rain immediately and stop. Do not retry, swallow, or work around it silently.

**Why:** Rain wants visibility into errors as they happen, not after a retry loop that may mask the real issue or waste time.

**How to apply:** On the first error from any tool call (Bash, MCP, GitHub, etc.), report the error message verbatim and ask Rain how to proceed. Never issue a second attempt without explicit instruction.
