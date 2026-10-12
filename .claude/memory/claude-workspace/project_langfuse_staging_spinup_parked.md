---
name: langfuse-staging-spinup-parked
description: "Langfuse staging on EKS — live at langfuse.staff.9sta.dev with JumpCloud SSO; open items (liveness-probe boot race, SSO button label) and the chart-value traps"
metadata:
  node_type: memory
  type: project
  repo: chat-retrieval
  originSessionId: 61a91f67-20bb-48ce-a012-06238557c79b
  modified: 2026-09-30T13:34:23.520Z
---

As of 2026-09-30 Langfuse runs on eks-staging (parent AIH-371) and JumpCloud SSO is live
(AIH-398, chat-retrieval #1568 merged). Delivery chain: k8s-flux → k8s-apps
(`sources/chat-retrieval.yaml`, `services/langfuse*.yaml`) → chat-retrieval `main`
`deployment/{langfuse,clickhouse}/`. Source polls every 5m; merging to `main` is the deploy.
The `Langfuse / Deploy Staging` GHA only applies `terraform/langfuse` — it never touches
the manifests.

**Hostname is `langfuse.staff.9sta.dev`**, not `langfuse.9fin-staging.tech` —
`nextauth.url` is `https://langfuse.${dns_internal}`. JumpCloud redirect URI:
`https://langfuse.staff.9sta.dev/api/auth/callback/custom` (custom provider, id `custom`),
client auth **Client Secret POST**. Check `NEXTAUTH_URL` in the pod before quoting a host.

**Open items:**
- Web pods race the liveness probe at boot: init takes ~25s, first requests stay slow, and
  the chart default (20s delay, 3 × 10s, 5s timeout) kills at ~50s — rollouts sometimes
  hit the HelmRelease 10m timeout and roll back. Not node- or CPU-bound (node CPU ~12%).
  Fix: `langfuse.web.livenessProbe` `initialDelaySeconds: 60`, `timeoutSeconds: 10`; the
  chart 2.1.1 has no `startupProbe`. No PR yet.
- SSO button reads "CustomSSOProvider" — `AUTH_CUSTOM_NAME` doesn't set the label;
  the right key is unverified.

**Chart-value traps** (CI never renders the chart — `helm-charts: "false"`):
`clickhouse.host` needs `https://`; `postgresql.args` not `postgresql.auth.args`;
`s3.region` explicit (default `"auto"`); S3 Pod Identity works by omitting access keys;
custom OIDC `issuer` must have no trailing slash (Langfuse appends `/.well-known/…`
verbatim, JumpCloud 307s `//`, openid-client won't follow). Secret keys render as bare
`secretKeyRef` — a missing SSM param means `CreateContainerConfigError` on next roll.
SSM passwords must avoid URL-breaking characters (entrypoint doesn't percent-encode).

ClickHouse Cloud IP access list holds the NAT EIP `34.251.190.24/32`; never add laptop
egress (Netskope shared POP). Related: [[langfuse-bucket-name-globally-taken]].
