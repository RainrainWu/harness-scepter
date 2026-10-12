## Review habits (cross-repo)

- [Verify PR diff size, not title](feedback_verify-pr-diff-size-not-title.md) — a brief calling a merge "a trivial bump" can be wrong; confirm via `git diff --stat` and `gh pr view --json files`.
- [Verify claims at the source](reference_verify-claims-at-the-source.md) — compound review threads get half-addressed, and sibling clones sit behind `origin/main`; read the primary source, not the paraphrase.
- [Verifying SHA-pinned GitHub Action bumps](reference_verify-sha-pinned-github-action-bumps.md) — annotated tags need a second deref or you report a false mismatch; the compare file list closes the input-surface question.
- [Verify provider JSON schema without the terraform CLI](reference_verify-terraform-provider-json-schema-without-cli.md) — pre-commit gives no schema signal for `jsondecode()` blobs; use the provider's generated docs + test fixtures.
- [Scale-to-zero metric math](reference_sic-scale-from-zero-metric-math-and-comment-drift.md) — sum `visible+not_visible` to protect in-flight work from scale-in; the wake alarm's asymmetry is deliberate (from closed SIC #362).

## Org conventions and shared modules

- [CODEOWNERS always names a team](reference_codeowners-team-only-convention.md) — individuals only ever sit beside a team; an individual-only rule self-locks under the org code-owner ruleset.
- [`Owner` tag is live IAM authorization](reference_aws-sso-owner-tag-abac.md) — aws-sso builds a `StringEquals aws:ResourceTag/Owner` allow over ~55 actions, with the team list discovered from Identity Center groups.
- [CI-only tflint required-tag contract](reference_gha-terraform-tflint-required-tags.md) — the 6 keys `gha-terraform/.tflint.hcl` demands (no `Compliance`), how to run it locally, and why a clean run proves keys but never values.
- [Review-app tfvars inheritance](reference_9fin-review-app-tfvars-inheritance.md) — review apps load the full env `config.tfvars` as the sole `-var-file`, so they inherit staging's destinations too unless gated explicitly.
- [SSM parameter KMS role gate](reference_9fin-ssm-parameter-kms-role-gate.md) — a new SecureString needs the shell *and* the group CMK's `key_service_roles`; grants differ per group, and OIDC client IDs are `String` by convention.
- [Terraform rename-hazard triage](reference_terraform-rename-hazard-triage.md) — apply is gated on push to main, so a file absent from `origin/main` has no state entry; short bucket names risk `BucketAlreadyExists`.
- [tfm-aws-ecs-app v3 DNS + alarm contract](reference_tfm-aws-ecs-app-v3-dns-and-alarm-contract.md) — hostname construction (incl. `migration-` prefix), the CW 80% util alarms a scale-in trips, and the scalable-target `resource_id`.
- [tfm-aws-rds-postgres parameter-group facts](reference_tfm-aws-rds-postgres-parameter-group-facts.md) — the `list(map(string))` shape is proven in three prod repos, adding params is in-place, and the swap alarm ships disabled.
- [tfm-aws-rds-postgres ingress model](reference_tfm-aws-rds-postgres-ingress-model.md) — six rule sets; the `netskope` 5432 rule is unconditional, so "only `service_access` can reach the DB" is always false.
- [tfm-aws-rds-postgres alerting topic is closed](reference_tfm-aws-rds-postgres-alerting-topic-closed.md) — its policy scopes publish to the module's own alarm ARNs; a foreign alarm's publish is silently denied.
- [RDS storage/alarm coupling](reference_rds-storage-alarm-coupling.md) — `allocated_storage` is the disk, the free-storage alarm threshold and the gp3 IOPS tier at once; since v1.9.5 that includes replicas.
- [eks-pod-identity `policy_name_prefix` is inert](reference_eks-pod-identity-policy-name-prefix-inert.md) — v2.x names a custom policy from `var.name`; the prefix only touches canned policies, and `~> 2.0` floats the provider floor.
- [SageMaker VPC egress, settled from docs](reference_sagemaker-vpc-egress-doc-answers.md) — network isolation still routes artefact downloads through your ENIs; ECR pull, DNS and Logs do not.

## chat-retrieval

- [QA harness limits](reference_chat-retrieval-qa-harness-limits.md) — never quote a hook total; which hooks pass while validating nothing, the patch-swap recipe, and the local Terraform checks that need no init/plan.
- [Verifying Langfuse manifests](reference_langfuse-helm-values-verification.md) — `deployment/**` has zero CI; the chart tarball's helm-unittest suite, the `auth.providers` env rule, and the exact S3 API set Langfuse issues.
- [Arize Phoenix ECS scaling ceilings](reference_arize-phoenix-ecs-scaling-facts.md) — 75%-of-task-size autoscaling turns a task-size bump into a scale-in, and Phoenix is one uvicorn process with a fixed 15-conn pool per engine.
- [RDS AWS-managed KMS exception](reference_chat-retrieval-rds-aws-managed-kms-exception.md) — the four prod DBs are allowlisted onto the AWS-managed key (PLA-48), staging is not; renaming a prod DB silently drops it off.
- [OpenInference attribute dual-write](reference_chat-retrieval-openinference-metadata-dual-write.md) — `using_attributes` never reaches the raw root span, so each field must be set per channel; tenant/template are child-only today.

## document-extraction

- [document-search-ingestion QA recipe](reference_document-extraction-doc-search-ingestion-qa-recipe.md) — run tox/pre-commit without `task`; the DVC hook's ".pdf not in cache" chatter isn't a failure.
- [SQS event cross-repo contract](reference_doc-search-ingestion-sqs-event-cross-repo-contract.md) — publishing is the only ingestion trigger; queue split by doc class, why private keys need no `ingest_object`, and the delete-then-publish ordering.

## search-infra-connector

- [Inspection guide](reference_search-infra-connector-inspection-guide.md) — load whenever reviewing this repo: what you can't run locally, pre-commit blind spots, the silent-write trap family (incl. publish-or-never-ingested), tenant/partition invariants, ES role patterns.
- [Permanent vs transient error classification](reference_search-infra-connector-permanent-error-classification.md) — Permanent deletes with no redrive; S3 errors are uniformly Permanent, and "not found" must never share a class with "read failed".
- [Pydantic tightening is a silent-delete risk](reference_sic-awaredatetime-naive-timestamp-source.md) — trace the producer repo's contract, and reject a write-path-only fix: stored data is only reachable by a read-boundary validator.
- [ES `_delete_by_query` wire contract](reference_es-delete-by-query-wire-contract.md) — `timeout` is not an overall deadline, `conflicts=proceed` leaves the doc undeleted, response keys are unconditional, `cause` vs `reason`, routing copied for free.
- [`ingest_source` multi-doc batching](reference_ingest-source-multi-doc-batching.md) — one SQS message can carry several document_uuids; a raise inside a per-doc loop starves every doc behind it on every redrive.
- [No sweep repairs a failed delete](reference_sic-no-delete-repair-sweep.md) — the manual backfill and the daily staging-only catch-up both enumerate existing S3 artifacts, so a deleted document is never revisited.
- [External `ingest_object` object is never deleted](reference_sic-external-object-never-deleted.md) — in-place read/write/tag is real, the delete is not; the `s3:DeleteObject` grant and the "full object lifecycle" comment over-claim it.
- [tfvars is a Python config source](reference_sic-tfvars-is-a-python-config-source.md) — the top-level `config.tfvars` is parsed at import; blank lines and `#` comments crash it, and Terraform's "undeclared variable" warning invites a prod-breaking deletion.
- [tflint budget is a count, not a severity](reference_sic-tflint-reviewdog-annotation-ceiling.md) — missing `checks: write` caps the terraform root at 9 annotations, and `make pre-commit`'s error-only tflint sees none of them.
- [Renovate uv version blind spot](reference_sic-renovate-uv-version-blind-spot.md) — Docker's `uv` is 0.13.0 via Renovate while 13 CI `uv_version:` pins stay on 0.11.x; check both on every uv PR.
- [xdist_group markers are inert](reference_xdist-group-markers-are-inert.md) — nothing passes `-n`/`--dist`; they document intent, not active serialization.
- [SigNoz dashboard JSON traps](reference_signoz-dashboard-json-traps.md) — `custom_colors` composite keys need the brace before any suffix, and the SQS panels order series by array position; no tool catches either.
- [SigNoz provider creds are injected org-wide](reference_signoz-terraform-provider-cred-injection.md) — `gha-terraform` already sets the env vars; explicit `var.signoz_access_token` wiring defeats that and traps plan-only jobs.
