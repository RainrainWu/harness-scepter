---
name: linear-status-update-schema
description: "Linear MCP tools save_status_update/get_status_updates require `type: \"project\"|\"initiative\"` + `project` (uuid|name|slug); they reject `projectId`"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 4ce37847-4e81-4f1d-9a85-764017cde23a
  modified: 2026-08-14T21:08:16.505Z
---

`mcp__linear__save_status_update` and `mcp__linear__get_status_updates` share the same required-arg shape:

- `type`: **required**. `"project"` or `"initiative"`.
- `project`: uuid, name, or slug of the target project (or `initiative` for initiative updates).
- `body`, `health`, `id`, etc. as before.

**They do NOT accept `projectId`** — a call with `projectId` returns MCP error `-32602 unrecognized_keys: ["projectId"]` and `invalid_value` on the missing `type` field.

**How to apply:** any code / skill that talks to these tools must send `type: "project"` + `project: <uuid>` (never `projectId`). This came up in `/wrap-up-cycle` — the skill's reference (`references/read-linear.md`, `references/verify.md`) has been updated. If any other skill/agent that writes Linear status updates surfaces later, sanity-check its arg shape.

Note the Linear team key was renamed `DOCS` → `RTV` on 2026-08-14: **writes** by the old identifier fail with "Could not find issue", while reads still resolve it. Any tooling that writes to Linear by identifier must use the current key.
