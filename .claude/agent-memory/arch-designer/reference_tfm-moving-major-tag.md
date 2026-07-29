---
name: tfm-moving-major-tag
description: 9fin tfm-* Terraform modules maintain a moving major-version tag (vN) alongside exact vN.M.P tags — pin to vN to float within a major line
metadata:
  type: reference
  repo: search-infra-connector
---

9fin's reusable Terraform modules (e.g. `github.com/9fin/tfm-aws-ecs-app`) maintain a **moving major-version git tag** (`v3`) in addition to the exact `v3.M.P` release tags — the GitHub-Actions-style convention.

- `refs/tags/v3` resolves; `refs/heads/v3` 404s → `v3` is a **tag**, not a branch.
- The `v3` tag is re-pointed to the latest `v3.x.x` release on each release. Verified 2026-07-27: `?ref=v3` == `v3.14.4` == commit `cc7cf3d`.

**How to apply:** When a `git::...?ref=vX.Y.Z` module source is pinned to an exact patch, changing it to `?ref=vX` floats the caller to the latest release in that major line (auto-picks up patch/minor fixes, quiets Renovate per-patch PRs). Trade-off: git module refs are NOT captured by `.terraform.lock.hcl` (that only locks providers), so `?ref=vX` means `terraform init` resolves whatever the tag points at, at run time — less reproducible than an exact pin. To confirm what a `vN` ref points at without cloning, use `mcp__github__get_commit` with `sha: refs/tags/vN` and `sha: refs/heads/vN` to disambiguate tag vs branch. `mcp__github__list_tags`/`list_branches` are NOT available in this environment.
