---
name: tfm-moving-major-tag
description: 9fin tfm-* Terraform modules keep a moving major-version tag (vN) alongside exact vN.M.P tags — pin to vN to float within a major, at the cost of reproducibility.
metadata:
  type: reference
  repo: search-infra-connector
---

9fin's reusable Terraform modules (e.g. `github.com/9fin/tfm-aws-ecs-app`) maintain a **moving major-version git tag** (`v3`) alongside the exact `v3.M.P` releases — the GitHub-Actions convention. `refs/tags/vN` resolves while `refs/heads/vN` 404s, confirming it's a tag; it is re-pointed on each release.

**How to apply:** changing a `git::…?ref=vX.Y.Z` module source to `?ref=vX` floats the caller to the latest release in that major line, picking up patch fixes and quieting per-patch Renovate PRs. Trade-off: git module refs are **not** captured by `.terraform.lock.hcl` (which only locks providers), so `?ref=vX` means `terraform init` resolves whatever the tag points at, at run time — less reproducible than an exact pin.

To check what a `vN` ref points at without cloning: `mcp__github__list_tags`, or `mcp__github__get_commit` with `sha: refs/tags/vN` versus `refs/heads/vN` to tell tag from branch.
