---
name: 9fin-review-app-tfvars-inheritance
description: 9fin review apps load the full env config.tfvars as their sole -var-file, so no bespoke review-app tfvars file exists — a newly-required Terraform variable is safe once every env/region config.tfvars sets it.
metadata:
  type: reference
---

Chain for a `*-review-app-deploy.yml` workflow:
`9fin/gha-review-apps/review-app-deploy.yml` → `merge-tf-vars` →
`9fin/gha-docker-terraform/docker-terraform.yml` → `reencrypt-tfvars` →
`9fin/gha-terraform/terraform.yml` → `gha-terraform/plan`.

**At no point does a review app get a bespoke tfvars file.** The only extra `-var` flags injected
on top of the base file are `review_app_suffix=-<name>` (from `merge-tf-vars`) and
`image_tag=<sha>` (from `reencrypt-tfvars`). All values come from a single
`-var-file=<tf-config-directory>/config.tfvars` in `gha-terraform/plan/action.yml`, where the
directory resolves to `env/<environment>/<region>/` and `<environment>` is derived from the AWS
account name — exactly as in a normal deploy.

**Implication for review:** when a PR adds a new required variable (no default) to a module
consumed by a review-app-enabled service, do **not** go looking for a review-app-specific tfvars
file — there isn't one. Checking that every `env/<env>/<region>/config.tfvars` under that root
sets the variable is sufficient.

**Second-order consequence worth flagging:** because review apps inherit staging's tfvars
wholesale, they also inherit staging's *destinations* — shared observability endpoints, shared
IAM grants, shared buckets. A review app is not isolated by default; if isolation matters, it has
to be gated on `local.is_review_app` explicitly in the root.
