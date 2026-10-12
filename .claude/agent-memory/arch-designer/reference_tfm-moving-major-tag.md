---
name: tfm-moving-major-tag
description: 9fin tfm-* Terraform modules and the gha-terraform actions keep a moving major-version tag (vN) alongside exact vN.M.P tags, so a repo pinned to vN changes behaviour with no local diff.
metadata:
  type: reference
---

9fin's reusable Terraform modules (`tfm-aws-ecs-app`, `tfm-aws-rds-postgres`, …) and the
`gha-terraform` actions maintain a **moving major-version git tag** (`v1`, `v2`, `v3`) alongside the
exact `vN.M.P` releases — the GitHub-Actions convention. `refs/tags/vN` resolves while `refs/heads/vN`
404s, confirming it's a tag; it is re-pointed on each release.

**How to apply.** A `?ref=vN` source floats the caller to the latest release in that major line,
picking up patch fixes and quieting per-patch Renovate PRs. Two costs: git module refs are **not**
captured by `.terraform.lock.hcl` (which locks providers only), so `terraform init` resolves whatever
the tag points at *at run time*; and **behaviour can change with no diff in our repo**, which is the
root cause behind [[tfm-rds-postgres-traps]] and [[gha-terraform-tflint-annotation-cliff]]. When
reviewing anything that depends on a `vN`-pinned module's semantics, re-read the module at the
current deref rather than trusting a prior review.

To check what a `vN` ref points at without cloning: `mcp__github__list_tags`, or
`mcp__github__get_commit` with `sha: refs/tags/vN` versus `refs/heads/vN` to tell tag from branch.
