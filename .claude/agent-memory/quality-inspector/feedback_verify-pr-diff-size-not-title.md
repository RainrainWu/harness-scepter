---
name: verify-pr-diff-size-not-title
description: Never trust a task brief's characterization of what a merged commit contains — confirm the real diff independently.
metadata:
  type: feedback
  repo: search-infra-connector
---

A task brief's description of what landed from `main` can be wrong even when it reads as authoritative. On a DOCS-1141 post-merge check the brief said main had advanced by one trivial Renovate Docker-tag bump; the real diff was 13 files and 439 lines across `event.py`, `elasticsearch.py`, `sqs.py`, `telemetry.py`, `ingestion.py`, terraform and tests. The "one commit" framing was true, "trivial" was not.

**Why:** all invariant checks still passed, so it would have been reported as verified without anyone noticing the real scope of what merged.

**How to apply:** whenever an incoming merge or PR is described as "just a dependency bump", confirm independently via `git diff --stat <before>..<merge-commit>` — using first-parent-before vs merge result, not second-parent vs merge, which shows the whole feature diff instead — and `gh pr view --json files` on the real PR. Flag any mismatch between claimed and actual scope prominently, even when every documented invariant passes.
