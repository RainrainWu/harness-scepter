---
name: docstring-single-line
description: "Docstrings across every 9fin repo are a single-line brief — never multi-line, never Args/Returns/Raises blocks, never explanation paragraphs."
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 287e2279-025f-47c8-b78a-3317f87b85ec
  modified: 2026-07-29T21:49:25.312Z
---

Docstrings across every 9fin repo are a single-line brief — never multi-line, never Args/Returns/Raises blocks, never explanation paragraphs. Applies to modules, classes, methods, functions, and pytest fixtures alike.

**Why:** Rain's preference across all Python work — multi-line docstrings duplicate what well-named identifiers + type hints already say and rot faster than the code.

**How to apply:** If a paragraph feels unavoidable, refactor or rename until the one-liner is enough. Also enforced in `implement-issue/references/implementer-brief.md` rule 8 and the `code-implementor` agent; this memory covers ad-hoc edits outside those flows.
