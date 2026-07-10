---
name: codeowners-team-only-convention
description: Every 9fin repo's .github/CODEOWNERS uses @team-slug entries only, never individual GitHub logins; combined with the org-wide "Require PR review including codeowners" ruleset, an individual-login owner can self-lock their own PRs.
metadata:
  type: reference
  repo: cross-repo
---

Checked `.github/CODEOWNERS` in `chat-retrieval`, `document-extraction`, `aws-ssm-parameters`, and `repos` (2026-07-09) — all entries are `@9fin/<team-slug>` (teams), none use individual `@username` logins.

**Why this matters:** the 9fin GitHub org has an org-level branch ruleset "Require PR review including codeowners" (`require_code_owner_review: true`, `required_approving_review_count: 1`) active on `main` in at least `search-infra-connector` (likely org-wide — check `gh api repos/9fin/<repo>/rulesets` for a ruleset with `source_type: Organization`). GitHub does not count a PR author's own approval toward satisfying required-reviewer/codeowner checks. If a path's *only* listed codeowner is a single individual, and that individual is also the PR author (common in single-maintainer repos/services), the PR becomes unmergeable through normal review — no one else is a qualified codeowner for that path. If the individual is not the author, they become a hard bottleneck/single-point-of-failure for that path since teammates' approvals don't satisfy the codeowner requirement.

**How to apply:** when reviewing any new/changed `CODEOWNERS` file in a 9fin repo, flag Critical if any path-specific rule names only an individual `@username` (not a team) for paths that are actively developed — check `gh api repos/9fin/<owner>/<repo>/rulesets` first to confirm whether `require_code_owner_review` is enforced on that repo's default branch before deciding severity. Prefer teams, or team+individual combos (as seen in `chat-retrieval`'s file), to avoid self-lock and bus-factor risk. Cross-check the new/changed username via `gh api user` or team membership (`gh api orgs/9fin/teams/<slug>/members`) for correctness, but username correctness alone doesn't make the ownership *design* sound.
