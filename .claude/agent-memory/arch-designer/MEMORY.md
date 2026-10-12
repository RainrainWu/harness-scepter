## search-infra-connector — ingestion pipeline

- [Ingestion schemes](reference_ingestion-schemes.md) — registering a scheme; workflow enumeration is hard-coded; template list and `class_model_flat` are one contract
- [Ingestion-queue wire contract](reference_sic-ingestion-queue-wire-contract.md) — 3 raw `detail` fields; key-derived bucket-unaware scheme is a batch-abort poison pill; DELETE after S3 delete; dead S3-only branches
- [SQS message attributes](reference_sqs-message-attributes.md) — conventions and error-routing blast radius; live traffic carries only what the producer sets
- [Progressive-inference event loop](reference_progressive-inference-event-loop.md) — every write-back re-enqueues one continuation that drives next round or INDEX; staging waits for the daily catch-up
- [Queue routing & ECS autoscaling](reference_ingestion-queue-routing-and-ecs-autoscaling.md) — the sender picks the tier, the consumer's poll order is hard-coded; `capacity_min = 0` is scale-to-zero
- [Artifact-scan filter semantics](reference_sic-artifact-scan-filter-semantics.md) — `@timestamp` filter costs O(prefix) tag reads; `modified_since` is the cheap LastModified prefilter
- [primary_tenant not backfillable](reference_sic-primary-tenant-not-backfillable.md) — tenant docs live in-place in other teams' client-upload buckets; scan backfill lists only the canonical prefix
- [SQS retry window](reference_sic-sqs-retry-window.md) — 3600s x maxReceiveCount=3 is the only outage buffer, so short nacks need a higher count; task IAM lacks ChangeMessageVisibility
- [Time-partition module](reference_time-partition-module.md) — yearly/monthly share `yyyy.MM.dd` (January collision); routing is pipeline-only, so a flip needs no code or data migration

## search-infra-connector — code and infra conventions

- [Error classification](reference_sic-error-classification-by-exception-class.md) — retry routing is by exception class only; Permanent trades a DLQ record for a silent drop
- [chunk-order sort duplication](reference_sic-chunk-order-sort-duplication.md) — `__build_sort_key` plus a TF-managed search template chat-retrieval reads; change both
- [access_control is write-only](reference_sic-access-control-write-only.md) — nothing filters on it, so ACL changes aren't live security changes; `[]` survives `exclude_none` and clears the stored ACL
- [Terraform tag topology](reference_sic-terraform-tag-topology.md) — six roots not two; `ecr/` triggers a workflow that never applies it; SAM `template.yaml` is a fourth tag surface
- [No response-body guards on delete](feedback_sic-no-response-body-guards-on-delete.md) — raise only on `ApiError`/`TransportError`; body guards get struck in review (but no sweep actually exists)
- [README docs style](feedback_sic-readme-docs-style.md) — Rain's review pattern: tables over prose, no CLI examples, cut mechanism explanation

## Elasticsearch and telemetry

- [ES inference client](reference_es-inference-client.md) — `timeout=` vs `request_timeout`, `retry_on_status` sees only the outer status, `ApiError`/`TransportError` are siblings
- [ES users and roles](reference_es-users-and-roles.md) — file set and naming for a new bot; cluster `monitor` is the missed privilege; the SSM fan-out that breaks the SAM Lambdas
- [Telkit tracing / OTel](reference_telkit-tracing.md) — telkit spans are always INTERNAL; raw-OTel workaround for SigNoz service-map nodes; the port-based house pattern
- [chat-retrieval OTel topology](reference_chat-retrieval-otel-collector-topology.md) — config is baked into the image; three sidecars plus a shared AgentCore service all read one per-env file
- [X-Ray OTLP endpoint IAM](reference_xray-otlp-endpoint-iam-contract.md) — needs PutTraceSegments+PutTelemetryRecords (NOT PutSpans) plus account-level Transaction Search

## chat-retrieval and Kubernetes

- [langfuse tf root gates](reference_chat-retrieval-langfuse-tf-root-gates.md) — merging to main APPLIES to staging unattended, and pre-commit has no `terraform_validate` hook
- [chat-retrieval secret handling](reference_chat-retrieval-secret-handling.md) — the SSM shell lives in `aws-ssm-parameters`, values are populated out of band, IAM comes from remote-state outputs
- [eks-staging Pod Identity](reference_eks-staging-pod-identity-standard.md) — Pod Identity not IRSA; the association is AWS-side, so no k8s annotation and no GitOps-repo change
- [eks-staging node SG for datastores](reference_eks-staging-node-sg-datastore-ingress.md) — grant the node SG; `cluster_security_group_id` applies cleanly and still drops pod traffic
- [k8s-flux conventions & gate](reference_k8s-flux-conventions-and-gate.md) — no repo-local CI, lint-only org ruleset; each cluster's `flux-apps` reconciles `k8s-apps` from `main`

## Org-wide platform constraints

- [tfm moving major tag](reference_tfm-moving-major-tag.md) — `tfm-*` and `gha-terraform` keep a moving `vN`, so behaviour changes with no local diff
- [tfm-aws-rds-postgres traps](reference_tfm-rds-postgres-traps.md) — `allocated_storage` really resizes replicas, the 400 GiB IOPS cliff, `service_access`, Pritunl gone, resources created unasked
- [tflint annotation cliff](reference_gha-terraform-tflint-annotation-cliff.md) — CI dies at the 10th tflint finding of ANY severity; the config is central and `v2` moves
- [github-deploy role IAM deny](reference_github-deploy-role-iam-deny.md) — Admin minus `iam:CreateUser`/`CreateAccessKey`, so static access keys can never be Terraform-managed; roles are fine
- [github-deploy OIDC trust not env-scoped](reference_github-deploy-oidc-trust-not-environment-scoped.md) — prod role trusts no-environment subs, so `environment: prod` is approval-only
- [Owner tag is live ABAC](reference_owner-tag-is-live-abac.md) — `aws-sso` conditions team access on `ResourceTag/Owner`, so a retag moves human access — production only
- [Squash-merge stack resurrection](reference_squash-merge-stack-resurrection.md) — `git merge main` on a stacked child silently restores what review deleted; use `rebase --onto`
