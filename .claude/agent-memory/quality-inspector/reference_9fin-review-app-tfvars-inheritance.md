---
name: 9fin-review-app-tfvars-inheritance
description: How 9fin's reusable review-app GitHub Actions workflows source Terraform vars — review apps load the full env config.tfvars as the sole -var-file, so a newly-required variable with no default is safe as long as every env/region config.tfvars sets it; no separate review-app tfvars file exists to fall out of sync.
metadata:
  type: reference
---

Chain for a `*-review-app-deploy.yml` workflow (e.g. `chat-review-app-deploy.yml`):
`9fin/gha-review-apps/review-app-deploy.yml` → `merge-tf-vars` job → `9fin/gha-docker-terraform/docker-terraform.yml`
→ `reencrypt-tfvars` job → `9fin/gha-terraform/terraform.yml` → `9fin/gha-terraform/plan` (composite action).

At no point does a review app get a bespoke tfvars file. The only extra `-var` flags injected on
top of the base file are `review_app_suffix=-<name>` (from `merge-tf-vars`) and `image_tag=<sha>`
(from `reencrypt-tfvars`). The actual variable values come from a single
`-var-file=${{ steps.tf-config.outputs.directory }}/config.tfvars` in `gha-terraform/plan/action.yml`,
where the directory resolves to `env/<environment>/<region>/` — `<environment>` is derived from the
AWS account name (`staging` for `aws_account_name: staging`), same as a normal deploy.

**Implication for review:** when a PR adds a new required Terraform variable (no default) to a
module consumed by a review-app-enabled service, you do NOT need to separately check for a
review-app-specific tfvars file — there isn't one. Checking that every `env/<env>/<region>/config.tfvars`
under that module sets the variable is sufficient; review apps inherit whichever env's file the
account name resolves to. Confirmed while reviewing chat-retrieval PR #1360 (AIH-366) adding
`otel_config_file` (list(string), no default) to `agents-agentcore`.
