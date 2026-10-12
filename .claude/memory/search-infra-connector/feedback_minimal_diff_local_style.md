---
name: feedback-minimal-diff-local-style
description: "Rain rejects added scaffolding in edits — wrapper types, keyword-only markers, explanatory comments, multi-line docstrings"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 87c4ea1f-0ad0-4d11-83fb-55329c156870
  modified: 2026-09-03T15:11:34.716Z
---

When editing `search-infra-connector`, keep the diff to the change itself. Rain rejected, in one session: a `NamedTuple` wrapper for a 3-value return (plain tuple preferred), a `*,` keyword-only marker on a new bool param, an explanatory `#` comment above a new `if`, and a multi-line docstring.

**Why:** the repo has a settled style — no `NamedTuple`/`@dataclass` anywhere in `src/` or `tests/` (structured data is pydantic `BaseModel`), one-line docstrings everywhere, comments reserved for non-obvious invariants. Defensive scaffolding for hypothetical mis-wiring is noise, not safety.

**How to apply:** match the shape of the code already there — if a function returns an unlabelled tuple, extend it; if params are positional, add positional. One-line docstrings apply to `src/` too, not just `tests/` (where [[tests-claude-md]] documents it). Propose extra structure in prose and let Rain decide, rather than writing it into the edit.

**On comments specifically, the bar is zero.** In a later session (2026-09-03, RTV-1238) Rain asked to drop *four* separate comments I had added — a config-field explainer, a `_shard_doc`-tiebreaker rationale, a docstring paragraph on index mappings, and a "why no `text_hash`" note in a test — every one of which I had judged to be a genuine non-obvious "why". That judgement is consistently wrong here. Write the reasoning in the chat or PR description, never in the file; if a fact seems to need a comment, encode it in a name or a parameter instead.
