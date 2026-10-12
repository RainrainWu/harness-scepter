---
name: codeowners-team-only-convention
description: 9fin CODEOWNERS rules always name at least one @9fin team — individuals appear only alongside teams — because the org-wide code-owner-review ruleset lets an individual-only owner self-lock their own PRs.
metadata:
  type: reference
  repo: cross-repo
---

Re-checked 2026-10-12: `document-extraction`, `aws-ssm-parameters` and `repos` are team-only;
`chat-retrieval` (`nf_evals/`) and `search-infra-connector` (`src/`, `terraform/`, `tests/`) add
individual logins, but always **next to** `@9fin/<team>` entries. No path is owned by an individual
alone.

**Why it matters:** the org ruleset "Require PR review including codeowners"
(`source_type: Organization`) requires code-owner approval on `main`, and GitHub never counts the
author's own approval. A path whose only owner is one individual is unmergeable when that person
authors the PR, and a hard bottleneck otherwise.

**How to apply:** flag Critical on any new or changed `CODEOWNERS` rule naming only individuals for
an actively developed path; team or team+individual is fine. Confirm the ruleset applies to that
repo (`gh api repos/9fin/<repo>/rulesets`) before settling severity. Username correctness alone
doesn't make the ownership design sound.
