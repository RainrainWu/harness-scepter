---
name: chat-retrieval-otel-collector-topology
description: How chat-retrieval's OTel collectors are deployed and configured - the one-image/shared-per-env-config topology that decides the blast radius of any telemetry-export change.
metadata:
  type: reference
  repo: chat-retrieval
---

One collector image, `otel-chat-retrieval` (built from `docker/Dockerfile.otel`, base
`otel/opentelemetry-collector-contrib:0.139.0` — Contrib distro, so sigv4auth /
otlphttp / awsxray / filterprocessor / tailsamplingprocessor are all in the build),
runs in three deployments:

- **Chat ECS sidecar** — same task as the chat API; app exports to `localhost:4317`
  (`terraform/chat/__locals.tf`, `main.tf` sidecar container). Config path from
  `var.otel_config_file` (env `config.tfvars`), e.g. `/etc/otel-collector-config-staging.yaml`.
- **AgentCore standalone collector** — own Fargate service behind an internal NLB
  (`terraform/agents-agentcore/otel_collector.tf`, uses `tfm-aws-ecs-app` v3 with no
  facing ALB); the AgentCore runtime exports OTLP gRPC to the NLB. Same
  `/etc/otel-collector-config-<env>.yaml`.
- **Agent-run worker sidecar** — `terraform/agents-agentcore/worker.tf`, reads the
  separate `otel-collector-config-worker.yaml` (minimal forward-upstream). The worker
  only launches runs; agent execution spans come from the runtime container above, not here.
- **MCP ECS sidecar** — `terraform/mcp/main.tf` runs the SAME `otel-chat-retrieval`
  image with `command = ["--config=${var.otel_config_file}"]`, and
  `terraform/mcp/env/<env>/…/config.tfvars` points `otel_config_file` at the same
  `/etc/otel-collector-config-<env>.yaml`. So MCP is a **fourth** consumer of the shared
  per-env file. Critically, `terraform/mcp` has **no `iam.tf` and no X-Ray task-role
  policy**, so any pipeline in the shared config that needs AWS creds (e.g. the X-Ray
  `otlphttp/xray` exporter) will `AccessDenied` on the MCP sidecar. Grant MCP the policy
  or split MCP onto its own config file.

**The fact that bites:** config is **baked into the image** (`Dockerfile.otel`
`COPY ./otel/otel-collector-config* /etc/`), not mounted/SSM/Terraform-templated — so a
YAML change needs an image rebuild + redeploy, not a live push. `${env:...}` substitution
works inside the YAML for per-deployment values. The ECS sidecar and the AgentCore
standalone collector read the **same per-env file** (`otel-collector-config-<env>.yaml`),
so one edit to that file changes **both** runtime paths at once; you cannot enable a change
for ECS-only or AgentCore-only through config alone (needs a new file or an env-gated
endpoint). `staging`/`prod` files are identical except the `resource/env` value, which is
the de-facto per-env gate for adding a pipeline (land in staging first).

Existing trace pipelines fan out from one OTLP receiver: `traces/maincollector`
(SigNoz, strips LLM content via `transform/drop-llm-attrs`), `traces/arize`
(`filter/openinference-only`, keeps content), `traces/debug`. Reuse
`filter/openinference-only` (drops spans lacking `openinference.span.kind`) as the
"eval-relevant" predicate — every trace here is an agent run. See [[telkit-tracing]] for
where the app-side provider/spans come from.
