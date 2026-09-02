## Cross-repo

- [CODEOWNERS team-only convention](reference_codeowners-team-only-convention.md) — all 9fin repos use @team entries only; an individual-login owner can self-lock their own PRs under the org's code-owner-review ruleset.
- [Verify PR diff size, not title](feedback_verify-pr-diff-size-not-title.md) — a brief calling a merge "a trivial bump" can be wrong; confirm via `git diff --stat` and `gh pr view --json files`.
- [Verify each clause of multi-part review comments](reference_verify-each-clause-of-multipart-review-comments.md) — read the real thread; a diff can satisfy half of "do A and B" and still look addressed.
- [Verify provider JSON schema without the terraform CLI](reference_verify-terraform-provider-json-schema-without-cli.md) — pre-commit gives no schema signal for `jsondecode()` blobs; use the provider's generated docs + test fixtures.
- [SageMaker VPC egress, settled from docs](reference_sagemaker-vpc-egress-doc-answers.md) — network isolation still routes artefact downloads through your ENIs; ECR pull, DNS and Logs do not.
- [JumpStart `config_name` semantics](reference_jumpstart-sdk-config-name-semantics.md) — no "default" config exists (omitting it takes the top-ranked one), and the raise for a bad name lives in `types.py`.
- [tfm-aws-ecs-app v3 DNS + alarm contract](reference_tfm-aws-ecs-app-v3-dns-and-alarm-contract.md) — how service hostnames are built, the CW 80% util alarms a deliberate scale-in will trip (SigNoz ones are off by default), and the scalable-target `resource_id` for locally-owned autoscaling.
- [Review-app tfvars inheritance](reference_9fin-review-app-tfvars-inheritance.md) — review apps load the full env `config.tfvars` as the sole `-var-file`; no bespoke review-app tfvars file exists, so a new required var is safe once every env/region file sets it.

## chat-retrieval

- [QA harness limits](reference_chat-retrieval-qa-harness-limits.md) — `make pre-commit` dies on a CodeArtifact 401 in worktrees; the real ceiling is 15/16 hooks, and tflint/mypy pass while validating nothing.
- [Arize Phoenix ECS scaling ceilings](reference_arize-phoenix-ecs-scaling-facts.md) — 75%-of-task-size autoscaling turns a task-size bump into a scale-in, and Phoenix is one uvicorn process with a fixed 15-conn pool per engine.
- [tfm-aws-rds-postgres parameter-group facts](reference_tfm-aws-rds-postgres-parameter-group-facts.md) — the `list(map(string))` shape is already proven in three prod repos, adding params is in-place, and the swap alarm ships disabled.
- [RDS storage/alarm coupling](reference_rds-storage-alarm-coupling.md) — `allocated_storage` is the disk, the free-storage alarm threshold and the gp3 IOPS tier at once; since v1.9.5 that includes replicas, so a formerly-inert value now resizes on the next apply.
- [RDS AWS-managed KMS exception](reference_chat-retrieval-rds-aws-managed-kms-exception.md) — all four chat-retrieval DBs are allowlisted onto the AWS-managed key by design (PLA-48); renaming one silently drops it off and triggers CMK creation.
- [OpenInference metadata dual-write](reference_chat-retrieval-openinference-metadata-dual-write.md) — `chat_trace_context()` writes dotted `metadata.<key>` on the root span and one JSON `metadata` blob on children via `using_attributes`; not a collision, by design.
- [otel X-Ray gating derivation](reference_chat-retrieval-otel-xray-gating-derivation.md) — round 4's bool now has a round-5 `validation` block closing the missing-overlay crash-loop risk; mcp's list-var is the last hand-typed holdout.

## search-infra-connector

- [Inspection guide](reference_search-infra-connector-inspection-guide.md) — load whenever reviewing this repo: what you can't run locally, what pre-commit auto-fixes behind your back, the silent-write and signature-drift trap families, lint/type-checker blind spots, tenant and partition invariants, the inference design plus its two live defects and the visibility-timeout gap on three of four queues.
- [PermanentIngestionError deletes, never redrives](reference_search-infra-connector-permanent-error-classification.md) — S3-tagging ClientErrors are uniformly Permanent, so a transient failure is swallowed; flag when a new tag's ticket also rules out backfill.
- [`ingest_source` multi-doc batching](reference_ingest-source-multi-doc-batching.md) — one SQS message can carry several document_uuids; a raise inside a per-doc loop starves every doc behind it on every redrive.
- [xdist_group markers are inert](reference_xdist-group-markers-are-inert.md) — nothing passes `-n`/`--dist`; they document intent, not active serialization, despite claims otherwise.
- [SigNoz dashboard JSON traps](reference_signoz-dashboard-json-traps.md) — `custom_colors` composite keys need the brace before any suffix, and the SQS panels order series by array position; no tool catches either.
- [SigNoz provider creds are injected org-wide](reference_signoz-terraform-provider-cred-injection.md) — `gha-terraform` already sets the env vars; explicit `var.signoz_access_token` wiring defeats that and traps plan-only jobs.
- [Not-found vs. operation-failed taxonomy](reference_sic-not-found-vs-operation-failed-taxonomy.md) — a shared scan/scroll wrapper must take its exception class from the caller; hardcoding one conflates "zero hits" (Permanent) with "the read failed" (Transient) and gets silently swallowed by a `not-found`-shaped `except`.
- [Scale-from-zero metric math + comment drift](reference_sic-scale-from-zero-metric-math-and-comment-drift.md) — RTV-1239 huge-consumer: sum `visible+not_visible` (not visible-only) protects in-flight work from scale-in; check a PR's "restores X" claim against origin/main before crediting it.
- [Renovate uv version blind spot](reference_sic-renovate-uv-version-blind-spot.md) — Docker's `uv` tag climbs via Renovate PRs but CI's `uv_version:` action inputs (0.11.x) never get bumped; check both on every uv PR.
