# Suggested Changes — Postable Inline Edits

When a finding has a concrete fix that's a small edit to lines already in the diff, draft it as a GitHub ` ```suggestion ` so the PR author can click *Apply*. The main flow posts these; you never post directly.

**Draft a suggestion when** the fix is line-local: wrong conditional, missing guard/`None`-check, off-by-one, renamed TF variable or GHA input, wrong version pin, small refactor of adjacent lines.

**Do NOT draft a suggestion when** the fix isn't line-local — new file, multi-file refactor, added test, design change, or lines the diff doesn't show. Keep as prose and note *"no inline suggestion — change isn't line-local."*

## Anchoring rules (hard)

- Anchor to the **RIGHT** side of the diff (new file state) — added or context lines. Take line numbers from `get_diff` hunk headers; never guess them.
- The suggestion body is the **full replacement for the anchored line range** (`start_line`–`line`, verbatim, preserving exact indentation). GitHub swaps those lines for your block — partial fragments corrupt the file.
- One suggestion per contiguous range. Split unrelated fixes into separate records.

## In the chat review

````markdown
### Suggested changes
- 🔴 `retrieval/chunker.py:120` — guard empty `chunks`:
  ```suggestion
      if not chunks:
          return []
      return chunks[0]
  ```
````

## Machine-readable trailer (append as the very last thing in your message)

Omit entirely if there are no line-local suggestions.

```text
SUGGESTIONS
---
path: retrieval/chunker.py
start_line: 118
line: 120
side: RIGHT
rationale: Guard against empty `chunks` before indexing.
suggestion:
    if not chunks:
        return []
    return chunks[0]
---
path: ...
```

Field rules: `path` — repo-relative, exactly as in the diff. `start_line` — omit for single-line suggestions. `line` — last line of the range. `side` — always `RIGHT`. `rationale` — one line; becomes the text above the suggestion block. `suggestion:` — literal replacement lines, **no ` ```suggestion ` fences** (the main flow adds them).
