---
name: gha-terraform-tflint-required-tags
description: The org-wide required-tag contract lives in 9fin/gha-terraform/.tflint.hcl (6 keys, Compliance not among them), never appears in a service repo, and checks tag KEYS only — so a clean run is no evidence the values are right.
metadata:
  type: reference
---

# CI-only tflint: the required-tag contract, and how to run it locally

`9fin/gha-terraform/.tflint.hcl` is injected by the workflow and is **never present in a service
repo**, so no repo-local `make pre-commit` sees it. It enables the full `aws` and `terraform`
plugin rulesets, disables `terraform_standard_module_structure` (because of the `__variables.tf`
convention), and pins:

```
rule "aws_provider_missing_default_tags" {
  tags = ["Application", "Environment", "Owner", "Managed-By", "Product-Area", "Git-Repo"]
}
```

Six keys. **`Compliance` is not one of them** — removing a legacy `Compliance = "None"` is safe
under the lint contract, and a missing `Product-Area` is a real (if `Notice`-severity) finding.
This file is the machine-readable form of the platform-eng Tags RFC and is a better authority
than the Notion page.

**The rule checks keys only, never values (verified 2026-09-16).** A control run with
`owner = "totally-wrong-team"` and `product_area = "WRONG"` returns 0 findings. So a clean tflint
run is **not** evidence that a retagging PR's values are correct — prove values separately by
resolving the locals yourself and diffing the before/after maps (`git show <base>:<file>` vs the
working copy, plus a one-pass `local.X` substitution; no `terraform` CLI needed).

## Reproducing it locally

```
gh api repos/9fin/gha-terraform/contents/.tflint.hcl --jq .content | base64 -d > <scratch>/.tflint.hcl
# delete the `plugin_dir` and `signature = "pgp"` lines — tflint 0.58.1 rejects `signature`
cd <scratch> && TFLINT_PLUGIN_DIR=<scratch>/plugins tflint --init
cd <terraform-root> && TFLINT_PLUGIN_DIR=<scratch>/plugins tflint --config=<scratch>/.tflint.hcl --force
```

Run it against a `git archive <base-sha>` copy too — the before/after pair is what makes the
result evidence rather than assertion. On a root that consumes a child module, copy the **whole**
`terraform/` tree, not the single root directory, or relative `source = "../x"` calls error out
and mask the finding.

Three behaviours worth knowing:

- **It resolves indirection.** `default_tags { tags = local.tags }` is evaluated against the
  resolved map, so roots keeping tags in `__locals.tf` are checked identically to inline ones.
- **It only inspects `provider` blocks.** A child module with no AWS provider is never checked,
  and a SAM `template.yaml` is outside tflint entirely — those surfaces drift indefinitely with
  green CI.
- Deleting a hoisted tag local fires `aws_provider_missing_default_tags` *and*
  `terraform_unused_declarations` in the same run, so "zero unused declarations across the roots"
  **is** a sound proof that every hoisted tag local is referenced.

Related: [[aws-sso-owner-tag-abac]], [[sic-tflint-reviewdog-annotation-ceiling]].
