---
name: codeowners-team-only-convention
description: Every 9fin repo's CODEOWNERS uses @team entries only; combined with the org-wide require_code_owner_review ruleset, an individual-login owner can self-lock their own PRs.
metadata:
  type: reference
  repo: cross-repo
---

Checked `.github/CODEOWNERS` in `chat-retrieval`, `document-extraction`, `aws-ssm-parameters` and `repos` (2026-07-09) — every entry is `@9fin/<team-slug>`, none an individual `@username`.

**Why it matters:** the org has a branch ruleset requiring code-owner review (`require_code_owner_review: true`, 1 approval) on `main`, and GitHub never counts a PR author's own approval toward it. So if a path's only codeowner is one individual and that individual is the author, the PR is unmergeable through normal review. If they're not the author, they're a hard bottleneck — teammates' approvals don't satisfy the requirement.

**How to apply:** flag Critical on any new or changed `CODEOWNERS` path rule naming only an individual for actively developed paths. Confirm the ruleset is actually enforced on that repo first (`gh api repos/9fin/<repo>/rulesets`, look for `source_type: Organization`) before settling severity. Prefer teams, or team+individual combos. Username correctness alone doesn't make the ownership design sound.
