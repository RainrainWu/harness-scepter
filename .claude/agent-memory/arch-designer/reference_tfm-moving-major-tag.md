---
name: tfm-moving-major-tag
description: 9fin tfm-* Terraform modules maintain a moving major-version tag (vN) alongside exact vN.M.P tags — pin to vN to float within a major line
metadata:
  type: reference
  repo: search-infra-connector
---

9fin's reusable Terraform modules (e.g. `github.com/9fin/tfm-aws-ecs-app`) maintain a **moving major-version git tag** (`v3`) in addition to the exact `v3.M.P` release tags — the GitHub-Actions-style convention.

- `refs/tags/vN` resolves; `refs/heads/vN` 404s → `vN` is a **tag**, not a branch.
- The `vN` tag is re-pointed to the latest `vN.x.x` release on each release.

**How to apply:** When a `git::...?ref=vX.Y.Z` module source is pinned to an exact patch, changing it to `?ref=vX` floats the caller to the latest release in that major line (auto-picks up patch/minor fixes, quiets Renovate per-patch PRs). Trade-off: git module refs are NOT captured by `.terraform.lock.hcl` (that only locks providers), so `?ref=vX` means `terraform init` resolves whatever the tag points at, at run time — less reproducible than an exact pin.

To confirm what a `vN` ref currently points at without cloning: `mcp__github__list_tags`, or `mcp__github__get_commit` with `sha: refs/tags/vN` vs `sha: refs/heads/vN` to disambiguate tag from branch.
