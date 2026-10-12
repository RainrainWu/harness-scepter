---
name: sic-tflint-reviewdog-annotation-ceiling
description: search-infra-connector's terraform lint budget is a hard annotation count, not a severity gate — on-pr.yml's gha-terraform job lacks checks:write so reviewdog falls back to a writer that hard-fails above 9 annotations, while make pre-commit's tflint runs error-only and sees none of them.
metadata:
  type: reference
  repo: search-infra-connector
---

# The terraform lint budget is a *count*, and no local hook can see it

`.github/workflows/on-pr.yml`'s `plan-staging` job (`9fin/gha-terraform/.../terraform.yml@v2`)
grants `contents: read`, `pull-requests: write`, `id-token: write` — **no `checks: write`**. So
reviewdog's `github-pr-check` reporter 403s and falls back to a log writer that hard-fails above
**9** annotations. The failure comes from the *writer*, so `fail_level`/`fail_on_error` cannot
suppress it, and `filter_mode: nofilter` means every PR is charged the whole root's findings, not
its own diff. The tag is moving (`@v2`), so a central `.tflint.hcl` change can add a finding and
break an untouched PR.

**Neither local hook detects this.** `make pre-commit`'s `terraform_tflint` runs
`--minimum-failure-severity=error` and every `terraform_unused_declarations` finding is a
*warning*, so the hook is green at 0 findings and at 50. Reproduce the real number yourself:

```
tflint --chdir <repo>/terraform            # current tree
git -C <repo> archive HEAD terraform | tar -x -C <scratch>   # then --chdir the copy
```

No `.tflint.hcl` exists in this repo, so a local run uses the bundled `recommended` preset only
and **cannot see the central provider-tag rule** — expect your local count to be one lower than
CI's, and say so rather than claiming parity. Recipe for the central config:
[[gha-terraform-tflint-required-tags]].

Two details that decide a headroom claim: a `# tflint-ignore:` comment applies to the *next line*,
so one sitting above another comment suppresses nothing — confirm by count, not by presence. And
the baseline moves: the top-level `terraform/` root was measured at 0 findings on 2026-09-15, so
re-measure rather than assuming headroom.
