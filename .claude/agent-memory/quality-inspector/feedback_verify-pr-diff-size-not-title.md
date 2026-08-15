---
name: verify-pr-diff-size-not-title
description: For post-merge legitimacy checks, never trust a ticket/task's characterization of what a merged commit contains — verify actual diff size via gh pr view --json files.
metadata:
  type: feedback
  repo: search-infra-connector
---

When asked to do a "post-merge legitimacy check" (merging `main` into a feature branch and confirming nothing broke), the task brief's description of what landed from `main` can be stale or wrong even when it looks authoritative (e.g. "only one commit, a Renovate Docker-tag bump").

**Why:** During DOCS-1141 R-post-merge check (PR #321, search-infra-connector), the brief said main only advanced by a trivial Renovate Docker-tag-bump commit (`93d5858`). `git diff --stat` between the pre-merge feature tip and the merge commit showed a 13-file, 439-line diff touching real source files (`event.py`, `elasticsearch.py`, `sqs.py`, `telemetry.py`, `behaviors.py`, `ingestion.py`, terraform, tests) — not just a Dockerfile line. Cross-checking with `gh pr view <n> --json files` against the real GitHub PR confirmed the PR itself (despite its Renovate-style title) legitimately contained that much content; the "one commit" framing was true but "trivial" was misleading. All invariant checks still passed against the merged tree, so this didn't change the verdict, but it would have been reported as verified without ever noticing the real size of what merged in.

**How to apply:** Whenever a task describes an incoming merge/PR as "just a dependency bump" or similarly trivial, independently confirm via `git diff --stat <before>..<merge-commit>` (using the correct parent — first-parent-before vs merge result, not second-parent vs merge result, which shows the whole feature diff instead) AND `gh pr view --json files` on the actual PR. Flag any mismatch between the claimed scope and the real diff size prominently in the report, even if all documented invariants still pass.
