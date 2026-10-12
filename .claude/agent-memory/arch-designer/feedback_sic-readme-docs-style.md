---
name: sic-readme-docs-style
description: Rain's review style for search-infra-connector README docs PRs — tables over prose, no shell examples, cut mechanism explanation
metadata:
  type: feedback
  repo: search-infra-connector
---

When reviewing docs additions to `search-infra-connector/README.md`, Rain (`rain-9fin`) consistently pushes for:

- **Tables, not bullet lists or bold-lead paragraphs**, for any enumerable set (queue tiers, caveats, attributes).
- **No shell/`zsh`/`aws` CLI invocation examples** — the team drives these flows from the Python SDK, so a CLI snippet is dead weight.
- **Only the novel attribute/field gets explained.** Generic SQS/EventBridge message shape, and example bodies for events already documented elsewhere, get dropped.
- **Mechanism explanation is over-explanation.** Paragraphs deriving *why* something behaves a way (batch-abort blast radius, IAM action rationale, cross-account caveats) get cut to a sentence or a table cell.

**Why:** the README is an operator quick-reference, not a design doc. Depth belongs in the code, tests, or the ticket. Observed on PR #372 (RTV-1289), where all nine review threads were variants of "shorter / tabulate / drop".

**How to apply:** when drafting a README section for this repo, start at roughly a third the length instinct suggests, lead with a table, link the reference test instead of narrating behaviour, and omit CLI examples. Note that a prior refinement round's decision to *keep* something (e.g. the instant-queue aside) can still be reversed by Rain on the next pass — surface the contradiction, don't silently re-add.
