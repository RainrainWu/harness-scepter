# Inline findings — postable per-line threads

When a Critical or Warning finding has a `path:line` anchor in the diff, it becomes its own inline comment (a separate discussion thread) via `add_comment_to_pending_review`. Two flavours:

- **Suggestion** — the fix is line-local. Draft it as a GitHub ` ```suggestion ` so the PR author can click *Apply*.
- **Comment** — the finding is anchored to specific code but the fix isn't line-local (design change, added test, multi-file refactor). Post as prose only; the discussion thread stays pinned to the code so author + reviewers can debate the fix without losing the anchor.

Un-anchored findings (missing tests, CI failures, general design notes) go into the top-level review body, not the inline stream. Approved / confirmation bullets also stay in the body.

The main flow posts all entries; you never post directly.

## Draft a suggestion when
The fix is line-local: wrong conditional, missing guard / `None`-check, off-by-one, renamed TF variable or GHA input, wrong version pin, small refactor of adjacent lines.

## Draft a plain comment (no `\`\`\`suggestion\`\`\`) when
The finding is anchored to specific code but the fix isn't line-local — a call needs a re-arch, a class needs a new test, a shape needs a design decision, or the change spans files the diff doesn't show. Keep the discussion pinned to the code, but leave the fix to the author.

## Anchoring rules (hard, both flavours)

- Anchor to the **RIGHT** side of the diff (new file state) — added or context lines. Take line numbers from `get_diff` hunk headers; never guess them.
- One entry per contiguous range. Split unrelated findings into separate entries.

## Suggestion-specific rules

- The suggestion body is the **full replacement for the anchored line range** (`start_line`–`line`, verbatim, preserving exact indentation). GitHub swaps those lines for your block — partial fragments corrupt the file.

## In the chat review

Render both kinds under a single heading so Rain can scan:

````markdown
### Inline threads (5)
- 🔴 `retrieval/chunker.py:120` — guard empty `chunks` (suggestion):
  ```suggestion
      if not chunks:
          return []
      return chunks[0]
  ```
- 🟡 `src/config.py:453` — `db1_uri` required at import but Terraform never sets `DB1_URI` (comment): Lambda will `pydantic.ValidationError` at cold start; needs a design decision (drop field / add default / wire env var).
````

Keep the raw trailer out of chat.

## Machine-readable trailer

Append as the very last thing in your message. Omit entirely if there are no anchored findings (the top-level body carries everything in that case).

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
path: src/config.py
line: 453
side: RIGHT
rationale: |
    `db1_uri` is required (`str`, no default), but `terraform/document_search_ingestion/lambda.tf` never sets `DB1_URI`. The Lambda will `pydantic.ValidationError` at cold start on the next deploy.

    Options — drop the field, give it a default, or wire the env var. Needs a design call.
---
path: ...
```

Field rules:
- `path` — repo-relative, exactly as in the diff.
- `start_line` — omit for single-line entries.
- `line` — last line of the range.
- `side` — always `RIGHT`.
- `rationale` — one line for short findings, or a folded / literal YAML block for longer prose (`rationale: |`). Becomes the inline-comment body. For suggestion entries it renders as the text ABOVE the ` ```suggestion ` block; for comment entries it IS the whole body.
- `suggestion:` — **optional**. Present → the entry is a clickable suggestion; content wraps in ` ```suggestion ` (the main flow adds the fences). Absent → the entry is a plain discussion comment pinned to the anchor.
