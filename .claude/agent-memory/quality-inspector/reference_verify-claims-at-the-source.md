---
name: verify-claims-at-the-source
description: Two recurring ways a review claim looks settled but isn't — a compound review thread half-addressed, and a sibling clone parked on a feature branch answering "not there" for content that is on main. Read the primary source, not the paraphrase.
metadata:
  type: reference
---

# Read the primary source, not the paraphrase

## Compound review threads are satisfied clause by clause

When a round's stated purpose is "addresses N review threads", don't trust the task framing or a
reply saying "Addressed". Pull the thread text (`mcp__github__pull_request_read`, `method:
get_review_comments`) and check each clause as an independently verifiable diff fact.

Confirmed real gap: a comment read "Make it explicitly used instead of autouse, **and** reset at
the end of the test case." The diff implemented the second clause and silently left
`autouse=True`. Tests passed and pre-commit was clean, because both forms are functionally
harmless — nothing surfaces a half-applied instruction.

**Corollary:** a confirmed gap can be legitimately closed by a recorded decision instead of a
diff. Once an override comes from the author or reviewer *directly* — not from a task-description
paraphrase — don't re-raise it on later passes.

## Sibling clones under `~/Repositories/9fin/` are routinely behind or on a feature branch

A plain `grep -rn <thing> /Users/rainwu/Repositories/9fin/<repo>` then returns a confident
**false negative** and makes a correct doc claim look fabricated. Observed repeatedly, including
2026-09-25 when `chat-retrieval` was 18 commits behind `origin/main`.

**How to apply:** before grepping a sibling clone to verify a claim about another repo's `main`,
either `git -C <repo> status -sb` first, or skip the working tree entirely —
`git -C <repo> show origin/main:<path>` and `git log origin/main -- <path>`. When the clone's own
`origin/main` ref may also be stale, read GitHub directly:
`gh api repos/9fin/<repo>/contents/<path> -H "Accept: application/vnd.github.raw"`.

Related: [[verify-pr-diff-size-not-title]], [[terraform-rename-hazard-triage]].
