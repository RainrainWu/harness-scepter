---
name: pytest-invocation
description: "When invoking pytest directly, use the `pytest` command — never `python -m pytest`"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 287e2279-025f-47c8-b78a-3317f87b85ec
  modified: 2026-08-14T21:08:11.292Z
---

Use the `pytest` command directly when invoking pytest, not `python -m pytest`.

**Why:** Rain's preference. `python -m pytest` implicitly adds the current directory to `sys.path`, which can mask test-discovery/import issues that would surface with the bare `pytest` command. Using `pytest` catches those problems earlier.

**How to apply:**
- When suggesting a manual pytest invocation, prefer `pytest <args>` (or `uv run pytest <args>` inside a uv-managed project).
- When briefing sub-agents (code-implementor, quality-inspector), tell them the same — no `python -m pytest`, even in scripts or subprocess calls.
- Makefile targets like `make test` (which under the hood call `uv run pytest`) are still fine — Rain's rule is about direct invocations, not the Makefile layer.
- Applies across all 9fin repos.

`make test` remains the preferred entry point for the search-infra-connector unit suite; this rule only kicks in for ad-hoc direct calls.
