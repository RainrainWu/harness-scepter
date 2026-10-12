---
name: commit-messages-one-line
description: Commit messages Claude writes are strictly one line — no body; reasoning goes in the PR description
metadata: 
  node_type: memory
  type: feedback
  repo: workspace
  originSessionId: 8dd5f044-fd14-426f-b212-474d031b7486
  modified: 2026-09-22T15:41:26.785Z
---

Commit messages written on Rain's behalf are **strictly one line, brief and neat** — Conventional Commits shape (`<type>: <TICKET-ID> <summary>`), imperative, ideally under ~72 characters, and **no body**. Set 2026-09-22 after a session where every commit carried three or four explanatory paragraphs.

**Why:** the reasoning has a better home. The PR description is where reviewers actually read it, and unlike a commit message it can be corrected after the fact. A long commit body duplicates the description and is invisible in `git log --oneline`.

**How to apply:** pass a single `-m`. The things that silently produce a body are a second `-m`, a heredoc, and `-F <file>` — all three were how the long messages got written, so the absence of a body is a property of the *invocation*, not just the intent. `implement-issue`'s Rule 7 and its `pr-initiation` / `implementer-brief` references now say so. Merge commits are exempt — `resolve-conflict` uses `git commit --no-edit`, which takes git's own one-line default.

Same instinct as [[pr-comments-stay-one-line]]: generated prose stays minimal, and detail lives wherever it can be revised and is actually read.
