---
name: chat-retrieval-otel-collector-topology
description: chat-retrieval's OTel collectors are one image whose config is baked in at build time and shared across four deployments, so a YAML edit needs a rebuild and cannot be scoped to one runtime path.
metadata:
  type: reference
  repo: chat-retrieval
---

One image, `otel-chat-retrieval` (`docker/Dockerfile.otel`, base
`otel/opentelemetry-collector-contrib` — Contrib, so sigv4auth / otlphttp / awsxray / filter /
tailsampling are all present), runs in four places:

- **ECS sidecars** in the same task as the app — `terraform/chat`, `terraform/retrieval`,
  `terraform/mcp`. App exports to `localhost:4317`; config path comes from `var.otel_config_file`
  in each root's `config.tfvars`.
- **AgentCore: a shared standalone ECS service behind an internal NLB**
  (`terraform/agents-agentcore/otel_collector.tf`), *not* a per-task sidecar. The AgentCore runtime
  exports OTLP gRPC to the NLB. Its agent-run worker (`worker.tf`) does have its own sidecar, on the
  separate minimal `otel-collector-config-worker.yaml`.

**The fact that bites: config is baked into the image** (`COPY ./otel/otel-collector-config* /etc/`),
not mounted or SSM- or Terraform-templated — a YAML change needs an image rebuild and redeploy, not a
live push. Env-var substitution still works inside the YAML for per-deployment values.

All the sidecars *and* the AgentCore service read the **same** `otel-collector-config-<env>.yaml`, so
one edit changes every runtime path at once; you cannot enable a change for one of them through config
alone (needs a new file or an env-gated endpoint). Per-env gating is done by keeping a change in the
staging file only (staging currently also carries an `otlphttp/arize_ax` exporter prod lacks) — land in
staging first. The environment attribute key is a bare `deployment.environment`, not
`deployment.environment.name`.

**IAM asymmetry to check before adding an AWS-credentialed exporter:** `terraform/mcp/iam.tf` grants
only the rate-limit SSM policy — no X-Ray task-role policy — so any pipeline in the shared config
needing AWS creds will `AccessDenied` on the MCP sidecar. Grant MCP the policy or split it onto its own
config file.

Trace pipelines fan out from one OTLP receiver: `traces/maincollector` (SigNoz, strips LLM content via
`transform/drop-llm-attrs`), `traces/arize` and `traces/langfuse-self-hosted` (both
`filter/openinference-only`, keep content), `traces/debug`. Reuse `filter/openinference-only` as the
"agent-run" predicate. Verified origin/main 2026-10-12.

See [[telkit-tracing]] for the app-side provider and [[xray-otlp-endpoint-iam-contract]].
