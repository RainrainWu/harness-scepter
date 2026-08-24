---
name: verify-each-clause-of-multipart-review-comments
description: Check compound review asks clause-by-clause against the real thread text — an implementer can satisfy half of "do A and B" and mark the thread addressed, with nothing in CI or lint noticing.
metadata:
  type: reference
---

When a round's stated purpose is "addresses N review threads", don't trust the task framing or a reply comment saying "Addressed". Pull the thread text via `mcp__github__pull_request_read` (`method: get_review_comments`) and check the diff against each clause separately.

Confirmed real gap: a comment read "Make it explicitly used instead of autouse, **and** reset at the end of the test case." The diff implemented the second clause and silently left `autouse=True` untouched. Tests passed and pre-commit was clean, because both forms are functionally harmless — nothing surfaces a half-applied instruction.

**How to apply:** treat any paraphrase of a review thread as unverified until you've read the thread. For compound asks, verify each clause as an independently checkable diff fact rather than one holistic "was this addressed" judgment.

**Corollary:** a confirmed gap can be legitimately closed by a recorded decision instead of a diff. In the case above, Rain (author and sole reviewer) chose to keep `autouse=True` deliberately. Once an override comes from the author or reviewer directly — not from a task-description paraphrase — don't re-raise it on later passes.
