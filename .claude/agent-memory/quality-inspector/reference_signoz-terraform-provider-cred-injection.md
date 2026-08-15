---
name: signoz-terraform-provider-cred-injection
description: gha-terraform/docker-terraform reusable workflows already inject SIGNOZ_ACCESS_TOKEN/SIGNOZ_ENDPOINT env vars into every terraform plan/apply step org-wide, and the SigNoz/signoz provider natively reads them — a repo adding its own signoz_access_token variable/tf_vars plumbing is likely redundant and can create a real on-pr.yml plan-failure trap if the new required variable isn't threaded into every plan job.
metadata:
  type: reference
  repo: search-infra-connector
---

# SigNoz Terraform provider — credential injection is already org-wide

Confirmed (DOCS-1135 review, 2026-08-04) by decoding `9fin/gha-terraform/.github/workflows/terraform.yml@v2` (fetched via `gh api repos/9fin/gha-terraform/contents/...`, base64-decoded): the shared "Terraform plan" and "apply" steps **unconditionally** set

```yaml
env:
  SIGNOZ_ACCESS_TOKEN: ${{ secrets.SIGNOZ_ACCESS_TOKEN }}
  SIGNOZ_ENDPOINT: "https://9fin.eu.signoz.cloud"
```

on every terraform root across every repo that calls this reusable workflow (directly, or transitively via `9fin/gha-docker-terraform/.github/workflows/docker-terraform.yml@v2`) — not something DOCS-1135 added. Separately confirmed via web search that the `SigNoz/signoz` Terraform provider's own docs state `access_token`/`endpoint` "can be set using the environment variable `SIGNOZ_ACCESS_TOKEN`" / `SIGNOZ_ENDPOINT` — i.e. the provider has native env-var fallback, same pattern as `AWS_ACCESS_KEY_ID` for the `aws` provider. This strongly implies the platform team pre-provisioned this specifically so individual repos can write `provider "signoz" {}` (empty block) with zero custom secret-plumbing, as long as the org/repo secret `SIGNOZ_ACCESS_TOKEN` exists.

**The trap:** if a repo's `provider "signoz"` block instead explicitly sets `access_token = var.signoz_access_token` (a new required-with-no-default Terraform variable), Terraform enforces that variable has a value *before* the provider ever gets a chance to fall back to the env var — explicit reference always wins, so the free org-wide injection is silently defeated. Any GHA job that runs `terraform plan`/`apply` against that root without separately threading a value for the new variable (via `tf_vars` or `config.tfvars`) will hard-fail with "No value for required variable". DOCS-1135 added the `tf_vars`-encrypt-secret machinery to the two *deploy* workflows (`document-ingestion-infra-deploy-{staging,prod}.yml`) but not to `on-pr.yml`'s `plan-staging-type-agnostic` job (which also runs `terraform plan` against the same `terraform/document_ingestion_infra` root) — so every future PR touching that root would break CI plan, a real regression traced to the explicit-`var.` provider wiring choice, not to a GHA typo.

**How to apply:** whenever a diff adds a new Terraform provider block for a service that `gha-terraform`/`gha-docker-terraform` might already blanket-inject credentials for (grep the decoded reusable-workflow YAML for the provider's conventional env-var names, e.g. `<PROVIDER>_TOKEN`/`<PROVIDER>_ACCESS_TOKEN`/`<PROVIDER>_ENDPOINT`), check (a) whether the provider's own docs state native env-var support (web search "terraform-provider-X environment variable"), and (b) whether the new provider block references a `var.*` explicitly rather than leaving the field unset. If both (a) and (b) are true, flag the whole custom-variable + tf_vars-encrypt-plumbing pattern as likely redundant infra, and separately verify **every** GHA job that runs `terraform plan`/`apply` against that root (not just the deploy jobs) gets the new variable's value if the repo insists on keeping the explicit-`var.` wiring anyway — `on-pr.yml`'s plan-only jobs are the easiest to miss since they're not "the deploy path" people think about first.
