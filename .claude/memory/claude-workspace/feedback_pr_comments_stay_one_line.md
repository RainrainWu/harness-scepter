---
name: pr-comments-stay-one-line
description: "PR summary comments Claude posts (refinement/reconcile anchors) are strictly one line; detail goes in the per-thread replies"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: f533f3da-8ede-4c3f-963f-018ada2ed15a
  modified: 2026-09-22T07:35:25.859Z
---

PR-level summary comments posted on Rain's behalf are **strictly one line** — the `> 🤖 …` attribution and the substance on the same line, no blank line, no second paragraph. Tightened 2026-09-22 from the earlier "attribution heading + one line" (which was two lines); the `implement-issue` templates in `references/pr-refinement.md` R6.4 and `references/resolve-conflict.md` RC6.3 now carry the one-line form.

Original trigger was `search-infra-connector` #328, where a multi-paragraph refinement summary (what broke, failing test IDs, the fix, QA output) was posted where one line was wanted.

**Why:** the summary comment is an *anchor*, not a report — it marks that a round happened and points at a SHA. The diff, the commit message and CI already carry the detail, and a long bot comment pushes human discussion down the timeline.

**How to apply:** detail goes in the **per-thread replies**, next to the code it concerns, where the reviewer can resolve it in place — that is the right home for what changed, why, and what was rejected. Never in the anchor comment. Same instinct for `pr-review` post-backs: anchored findings get their own inline threads rather than being narrated in the review body. Related: [[no-clarifying-questions-in-claude-dir]], [[never-tag-people-in-writes]].
