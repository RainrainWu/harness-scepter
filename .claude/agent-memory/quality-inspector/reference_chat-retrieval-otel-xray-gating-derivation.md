---
name: chat-retrieval-otel-xray-gating-derivation
description: chat-retrieval's chat and agents-agentcore roots gate the eval-trace X-Ray IAM grant on an explicit `var.enable_eval_trace_export` bool (as of AIH-366 round 4) — the earlier `strcontains(otel_config_file, "cloudwatch")` filename heuristic this memory originally flagged was replaced, not just tolerated.
metadata:
  type: reference
  repo: chat-retrieval
---

**Superseded round 3's heuristic, as suggested.** Round 3 (2026-08-31) flagged
`local.exports_eval_traces = anytrue([for f in var.otel_config_file : strcontains(f, "cloudwatch")])`
as a filename-substring heuristic with a silent-failure mode on rename, and suggested an explicit
per-env boolean as the fix. Round 4 (same day, PR #1360) implemented exactly that — Rain's call was
to invert the dependency rather than add a second source of truth:

- `variable "enable_eval_trace_export" { type = bool, default = false }` replaces `otel_config_file`
  as a **variable** in both `terraform/chat/__variables.tf` and `terraform/agents-agentcore/__variables.tf`.
- `otel_config_file` becomes a **local**, derived: `concat(["/etc/otel-collector-config-${var.environment}.yaml"], var.enable_eval_trace_export ? ["/etc/otel-collector-config-cloudwatch-${var.environment}.yaml"] : [])`.
- `local.exports_eval_traces = var.enable_eval_trace_export` — one source of truth now drives both the
  collector's `command` (via `local.otel_config_file`) and the IAM gate (dynamic `statement` in chat's
  `ecs_task` policy; `count` on `aws_iam_policy.otel_collector_xray` in agents-agentcore). They cannot
  disagree by construction.
- All four tfvars (chat + agents-agentcore, staging + prod) set the bool instead of listing paths.

**Verified 2026-08-31 (round 4):** `var.environment` is the literal string `"staging"`/`"prod"` in
every tfvars file, and both `otel-collector-config-staging.yaml` and
`otel-collector-config-cloudwatch-staging.yaml` exist under `otel/`; no `*-cloudwatch-prod.yaml`
exists, and prod's flag is `false` so that path is never constructed. Grepped both roots for
`var.otel_config_file` — zero stale references; `chat/main.tf` and
`agents-agentcore/otel_collector.tf` both read `local.otel_config_file`.

**New residual risk (worth watching, not blocking):** the interpolation
`/etc/otel-collector-config-${var.environment}.yaml` still has no plan-time check that the file it
names actually exists in the container image — a future rename of the on-disk overlay would silently
produce a `--config=` flag pointing at nothing, same failure shape as before, just one level removed
(env-name interpolation instead of a `strcontains` match on a hand-typed list). The boolean removed
the *two-sources-that-can-disagree* problem; it did not add a schema check for the filename itself.
Terraform cannot see into the OTel collector's Docker image, so this ceiling is inherent, not a gap in
this diff.

**`terraform/mcp` was deliberately left asymmetric.** It still declares `otel_config_file` as a
`list(string)` **variable** set directly in tfvars (pre-round-3 shape) because MCP never exports eval
traces and so needs no `enable_eval_trace_export` flag. Its list is always exactly one env-derived
path today, making it a hand-maintained vestige of the old pattern sitting next to the new
derived-local pattern in siblings — flagged as a stylistic follow-up (deriving `local.otel_config_file
= ["/etc/otel-collector-config-${var.environment}.yaml"]` there too would remove the last hand-typed
path list), not a defect.

**Round 5 (2026-08-31) closed the residual risk this memory flagged in round 4.** Both roots'
`enable_eval_trace_export` variable gained a `validation` block:
`condition = !var.enable_eval_trace_export || fileexists("${path.module}/../../otel/otel-collector-config-cloudwatch-${var.environment}.yaml")`.
Verified independently (not just trusted from the diff):
- `path.module` + `../../otel/...` resolves correctly from both `terraform/chat/` and
  `terraform/agents-agentcore/` to the repo's `otel/` dir — confirmed with `os.path.normpath` against
  the real worktree tree, and `path.module` referencing plus cross-variable references
  (`var.environment`, a *different* variable from the one being validated) in a `validation` block
  both require Terraform >= 1.9 (hashicorp/terraform#33632 / the 1.9 "input variable validation
  enhancements" release) — both roots pin `~> 1.14.0`.
- `fileexists` (not `file`) is used, so a missing overlay surfaces the custom `error_message` instead
  of a raw function error.
- The `!flag ||` short-circuit means prod (flag off) always passes regardless of whether a
  `cloudwatch-prod.yaml` exists — and confirmed **no such file was created** in this round; prod
  rollout is still a separate, later decision.
- Ran the full patch-swap (see [[chat-retrieval-qa-harness-limits]] for the directory-scope gotcha
  this surfaced) and got a genuine 16/16 pre-commit pass including `terraform_tflint` and
  `terraform_trivy` on the reconstructed tree.

**Review-app comment is now in code, not just in review chat.** `terraform/chat/__locals.tf` states
plainly, right next to `is_review_app`: review apps inherit staging's tfvars and therefore also export
into the shared staging `aws/spans` X-Ray destination and hold the grant — "deliberate, not gated."
Rain explicitly declined adding `!local.is_review_app` to suppress this. Related:
[[9fin-review-app-tfvars-inheritance]].
