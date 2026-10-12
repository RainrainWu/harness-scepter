---
name: langfuse-helm-values-verification
description: How to prove a Helm values key or an IAM grant in chat-retrieval's deployment/langfuse manifests is real — deployment/** has zero CI, the chart tarball ships its own helm-unittest suite, the auth.providers env-name rule, and the exact S3 API set Langfuse issues.
metadata:
  type: reference
  repo: chat-retrieval
---

# Verifying Langfuse manifests in `chat-retrieval/deployment/`

The manifests live in **`chat-retrieval`** under `deployment/langfuse/` and
`deployment/clickhouse/`; **`k8s-apps` orchestrates them** and is not bypassed. Verified on
`main` 2026-09-25: `k8s-apps` has no team directories — it is `sources/chat-retrieval.yaml`
(a GitRepository), `services/langfuse.yaml` and `services/langfuse-clickhouse.yaml` (Flux
Kustomizations with `sourceRef: chat-retrieval` and `path: ./deployment/langfuse/${stage}`),
admitted by `environments/<stage>/kustomization.yaml`. `k8s-flux` reaches it from
`clusters/*/flux-apps.yaml`. So the chain is k8s-flux → k8s-apps → chat-retrieval.

Two dead designs will mislead anyone reading history: the per-team `genai-platform/langfuse/`
layout in `k8s-apps`, and the `services/` promotion-gate tree proposed in `k8s-flux` PR #79 with
`genai-platform` stacked on it in #81. Both PRs were closed unmerged and neither path exists on
`main`. Check the repo, not the PR record.

**`deployment/**` has no CI gate at all.** No workflow in `.github/workflows/` has a
`deployment/**` path trigger (`langfuse-*.yml` fire only on `terraform/langfuse/**`). The only
machine check is pre-commit's `check-yaml`, which proves the file parses and nothing more. Flux
reconciles the path straight from `main`, so a bogus Helm values key reaches staging silently.
Every values key in a review of these manifests must be checked by hand.

**Getting the chart** (no `helm`, `yq` or `pyyaml` binary on this host):

```
curl -sSL -o langfuse-<ver>.tgz https://github.com/langfuse/langfuse-k8s/releases/download/langfuse-<ver>/langfuse-<ver>.tgz
```

Version index: `https://langfuse.github.io/langfuse-k8s/index.yaml`. Parse with
`uv run --no-project --with pyyaml python -c ...`. **The tarball ships `tests/` — a helm-unittest
suite that is the strongest evidence available**: if a test already covers the shape you're
reviewing, upstream CI renders it and you need no local `helm template`.

**`langfuse.auth.providers` env derivation** (`templates/_helpers.tpl`, `langfuse.nextauthEnv`):
`AUTH_{providerName | snakecase | upper}_{optionKey | snakecase | upper}` — `jumpcloud.clientId`
→ `AUTH_JUMPCLOUD_CLIENT_ID`. The chart does not whitelist provider names, so a typo yields a
well-formed env var the app ignores; cross-check against
`langfuse/packages/shared/src/server/auth/*Provider.ts` and `web/src/env.mjs` at the tag matching
the chart's `appVersion`. An option value that is a map renders `valueFrom.secretKeyRef`
**without `optional: true`**, so a missing Secret key is `CreateContainerConfigError`, not an
empty env var. `langfuse.commonEnv` puts this on **both** web and worker deployments.

**The S3 API set Langfuse actually issues**, for sizing the Pod Identity policy.
`packages/shared/src/server/services/StorageService.ts` imports exactly `PutObjectCommand`,
`GetObjectCommand`, `ListObjectsV2Command`, `DeleteObjectsCommand`, `Upload` and `getSignedUrl`.
There is **no** `HeadBucket`, `CreateBucket`, `GetBucketLocation` or `ListMultipartUploads`. So:
`s3:ListBucketMultipartUploads` is not needed (the usual worry is unfounded);
`s3:GetBucketLocation` is gratuitous; presigned PUT/GET make no API call so the grant sits on the
*signing* principal, not the browser; `DeleteObjectsCommand` is checked per key so object-level
`s3:DeleteObject` suffices, while the preceding `ListObjectsV2` needs bucket-level `s3:ListBucket`.

**Two Helm-side gates on Pod Identity actually working.** The chart's `getS3ValueOrSecret` emits
`LANGFUSE_S3_*_ACCESS_KEY_ID` whenever a value or `secretKeyRef` is present, so Pod Identity is
reached only while `s3.accessKeyId`/`s3.secretAccessKey` are **absent** — provisioning the role in
Terraform is not sufficient. And `s3.<useCase>.prefix` defaults to `""`, so a prefix-scoped IAM
policy denies every write until `eventUpload`/`batchExport`/`mediaUpload` prefixes are set
explicitly. Nothing in the Terraform root can enforce or output either. Both are correctly set in
`deployment/langfuse/base/helmrelease.yaml` today — check they stay that way on any edit.

**Partial `langfuse.web.livenessProbe` overrides keep the chart's `values.yaml` defaults.**
Helm merges our values over the chart's `values.yaml` before rendering, so unset probe keys
come from there (path `/api/public/health`, timeout 5, success 1, failure **3**); the
template's per-field `| default` literals (e.g. `failureThreshold | default 5`) only apply if a
key is absent from `values.yaml` too. Confirmed live on eks-staging: `failureThreshold: 3`.

**Verified 2026-09-30: `auth.providers.<name>.<optionKey>` boolean options.** The generic loop in
`_helpers.tpl`'s `langfuse.nextauthEnv` (not a per-provider special case) renders any provider
option to `AUTH_{providerName|snakecase|upper}_{optionKey|snakecase|upper}`; a non-map, truthy
value hits `{{ $optionVal | quote }}`, and Helm/sprig's `quote` stringifies a Go bool, so
`providers.custom.allowAccountLinking: true` → env `AUTH_CUSTOM_ALLOW_ACCOUNT_LINKING` with
literal value `"true"` (not YAML boolean `true`). `tests/auth-providers_test.yaml` only exercises
string/secretKeyRef options, not booleans, but the sibling `AUTH_DISABLE_USERNAME_PASSWORD` test
in the same file confirms the bool→`"true"`-string `quote` behavior generally. On the app side
(`langfuse` tag matching the chart's `appVersion`, `web/src/server/auth.ts`), every provider does
`allowDangerousEmailAccountLinking: env.AUTH_<PROVIDER>_ALLOW_ACCOUNT_LINKING === "true"` — a
`README`-documented, next-auth-v4-native flag (pinned `next-auth: ^4.24.14` in `web/package.json`
at least through appVersion 4.35.0). Per next-auth's own docs, enabling it links to *any* existing
user matched by email, irrespective of whether that user has a password or a different provider's
OAuth account — that is the whole point of the "dangerous" naming, not a chart or Langfuse-specific
behavior, and `auth.ts`'s `signIn` callback adds no extra guard (no `email_verified` check) beyond
what the flag itself does.

Related: [[eks-pod-identity-policy-name-prefix-inert]],
[[chat-retrieval-qa-harness-limits]].
