---
name: chat-retrieval-langfuse-tf-root-gates
description: Merging a terraform/langfuse change in chat-retrieval APPLIES it to staging unattended, and the local pre-commit gate has no terraform_validate hook, so nothing checks the config before that apply.
metadata:
  type: reference
  repo: chat-retrieval
---

**Merging applies.** `.github/workflows/langfuse-deploy-staging.yml` calls
`9fin/gha-terraform/.github/workflows/terraform.yml@v2` with `tf_apply_enabled: true` on push to
`main`. `langfuse-on-pr.yml` is the same workflow with `tf_apply_enabled: false` (plan only).
Treat any `terraform/langfuse` diff as a production-grade change **at merge time**, not at a later
manual step — there is no gated apply job to wait on.

**Local gate is `make pre-commit`**, whose terraform hooks are `terraform_fmt`, `terraform_tflint`
and `terraform_trivy` — note **no `terraform_validate`**. So a config that fails `validate` gets
caught only by the CI plan. Trivy suppressions are inline `# trivy:ignore:AVD-...` paired with a
`#trivy-ignore-reason:` line; there is no `.trivyignore` and no repo-root `.tflint.hcl` (CI's tflint
config is central — see [[gha-terraform-tflint-annotation-cliff]]). No `.terraform.lock.hcl` is
committed, so adding a module source never conflicts on a lock.

Running `plan` locally needs real state in `422697756335-tfstate-eu-west-1` under
`nine aws exec -a staging`, plus `/langfuse/redis-auth-token` populated out of band — hand the
command to Rain rather than running it; CI covers it anyway.

Related: [[chat-retrieval-secret-handling]], [[eks-staging-node-sg-datastore-ingress]]
