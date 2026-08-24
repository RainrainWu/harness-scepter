---
name: signoz-terraform-provider-cred-injection
description: gha-terraform injects SIGNOZ_ACCESS_TOKEN/SIGNOZ_ENDPOINT into every terraform plan/apply step org-wide and the provider reads them natively — so a repo adding its own signoz_access_token variable defeats that and can trap any plan job not threading the new value.
metadata:
  type: reference
  repo: search-infra-connector
---

`9fin/gha-terraform/.github/workflows/terraform.yml@v2` unconditionally sets `SIGNOZ_ACCESS_TOKEN` and `SIGNOZ_ENDPOINT` on its plan and apply steps, for every terraform root in every repo calling it (directly or via `gha-docker-terraform`). The `SigNoz/signoz` provider reads both natively, same pattern as `AWS_ACCESS_KEY_ID` for the aws provider — so `provider "signoz" {}` with an empty block works with zero custom plumbing.

**The trap:** setting `access_token = var.signoz_access_token` instead makes Terraform require that variable *before* the provider can fall back to the env var — explicit reference always wins, and the free injection is silently defeated. Any job running `plan`/`apply` against that root without threading a value hard-fails with "No value for required variable". The easy miss is `on-pr.yml`'s plan-only jobs, since people wire up the deploy path first.

**How to apply:** when a diff adds a provider block for a service the reusable workflows might already inject credentials for, check (a) whether the provider docs state native env-var support, and (b) whether the block references `var.*` rather than leaving the field unset. If both, flag the custom-variable plus tf_vars plumbing as likely redundant — and if the repo keeps it anyway, verify **every** job running plan or apply against that root gets the value, not just the deploy jobs.
