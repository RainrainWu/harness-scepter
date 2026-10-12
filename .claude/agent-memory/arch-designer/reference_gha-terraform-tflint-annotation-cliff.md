---
name: gha-terraform-tflint-annotation-cliff
description: Every 9fin repo using gha-terraform silently fails CI at the 10th tflint finding of any severity, and because the tflint config is centrally owned behind a moving v2 tag a repo can break with zero local changes.
metadata:
  type: reference
---

`9fin/gha-terraform`'s `plan/action.yml` and `lint/action.yml` run `reviewdog/action-tflint` with
`reporter: github-pr-check`, `filter_mode: nofilter`, `fail_level: error`. Three consequences
invisible from the consuming repo:

**1. There is a hard 9-annotation ceiling, and it is not a tflint failure.** Caller jobs grant no
`checks: write`, so reviewdog's Checks API call 403s and it falls back to `GitHubActionLogWriter`,
whose `Flush` errors when `reportNum > 9`. **10 findings of any severity fail the step**, regardless
of `fail_level` — the error is `reviewdog: Too many results (annotations) in diff.` Warnings and
`info` findings count; `fail_level: error` does not protect you.

**2. The tflint config is not the repo's.** The action is passed a `.tflint.hcl` sparse-checked-out
from `9fin/gha-terraform`. A repo-local `.tflint.hcl` is ignored by CI entirely — it only affects
`make pre-commit`, and disabling a rule for one repo cannot be done there.

**3. That checkout is at `ref: v2`, a moving tag** (see [[tfm-moving-major-tag]]), so the rule set
changes under you. Observed 2026-09-15: `v2` moved mid-day, swapping the
`aws_provider_missing_default_tags` required tag `Compliance` → `Product-Area`; every root still
saying `Compliance` gained a finding instantly, and one repo sitting at exactly 9 went to 10. CI broke
on unchanged code, with runs before the move passing and runs after failing.

**The only tflint lever a consuming repo has is the `tflint_flags` input** (e.g.
`--disable-rule=RULE_NAME`); `reporter`, `level`, `filter_mode` and `fail_level` are hardcoded and
need a PR to `gha-terraform`.

**How to apply:** treat annotation count as a budget. Count current findings before advising on any
repo using `gha-terraform` (`gh run view <id> --log | grep -c "reported by reviewdog"`). At 8–9 the
repo is one upstream rule change away from an inexplicable break. Prefer fixes that *remove* findings
over fixes that merely get back under 10. `nofilter` means a PR touching zero `.tf` files still gets
the whole repo's findings, so this blocks unrelated PRs — and the same step runs in the deploy
workflows, so it blocks staging/prod applies too.
