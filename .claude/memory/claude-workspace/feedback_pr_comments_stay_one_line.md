---
name: pr-comments-stay-one-line
description: "PR comments Claude posts (refinement summaries especially) must be a single line, not a full explanation"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: f533f3da-8ede-4c3f-963f-018ada2ed15a
  modified: 2026-08-19T23:00:19.041Z
---

Comments posted to GitHub PRs on Rain's behalf stay to one line after the `> 🤖 ...` attribution heading. This came up on `search-infra-connector` #328, where a multi-paragraph refinement summary (what broke, the failing test IDs, the fix, QA output) was posted where one line was wanted.

**Why:** the PR diff, the commit message, and CI already carry the detail. A long bot comment pushes human discussion down the timeline and re-states what reviewers can already see.

**How to apply:** follow the `implement-issue` skill's R6 template literally — attribution heading, then one line naming what changed and the commit SHA. Detail belongs in the chat relay to Rain, the commit message, or an inline review thread — not the PR comment. Same instinct applies to `pr-review` post-backs: anchored findings go in their own inline threads rather than being narrated in the body. Related: [[no-clarifying-questions-in-claude-dir]].
