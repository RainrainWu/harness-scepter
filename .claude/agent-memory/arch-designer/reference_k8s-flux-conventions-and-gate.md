---
name: k8s-flux-conventions-and-gate
description: k8s-flux has no repo-local CI - its only gate is an org ruleset running lint, never kustomize build - plus its clusters/ vs core/ layout and the fact that each cluster's flux-apps Kustomization reconciles 9fin/k8s-apps.
metadata:
  type: reference
  repo: k8s-flux
---

Verified on `main` 2026-10-12.

**No repo-local CI.** `9fin/k8s-flux` has no `.github/workflows/` (`.github/` holds only `CODEOWNERS`
and `renovate.json`), no `mise.toml`, no `.pre-commit-config.yaml`. The green checks on its PRs come
from **org-level rulesets**, which is why grepping the repo for a gate finds nothing:

- "Require Nine Lint" — a `workflows` rule pointing at `lint.yaml` in
  `9fin/github-required-workflows`, running `nine lint --service-catalog-strict` via reviewdog.
  **Lint only**: it honours `.yamllint.yml` and `.service-catalog/` and does **not** run
  `kustomize build`, `envsubst`, or `flux schema validate`.
- "Require PR review including codeowners" — 1 approval, code-owner review required.
  `CODEOWNERS` is `* @9fin/engineering-platform @Sierra1011`, so every PR needs platform review.

Branch protection 404s (rulesets only). **Consequence:** a structural error here is caught by nothing
before it reaches the cluster — render locally before opening a PR. Contrast `9fin/k8s-apps`, whose
`validate.yaml` does the full build/substitute/schema chain.

**Layout.** Top level is only `clusters/` and `core/` (no `apps/`). `clusters/<cluster>/`
(`eks-staging`, `eks-production`, `eks-sandbox`) holds thin entrypoints: `flux-core.yaml` → `./core`,
`flux-apps.yaml`, `configmap.yaml` (ConfigMap `cluster-config`, the `substituteFrom` source),
`flux-instance.yaml`, `flux-operator.yaml`. `core/` is one directory per component
(`core/<component>/kustomization-<part>.yaml` + `kustomization.yaml`), chained with `dependsOn` and
listed by `core/kustomization.yaml`; per-environment differences come only from `cluster-config`
substitution.

**Apps come from `9fin/k8s-apps`.** Each `flux-apps.yaml` defines GitRepository `flux-apps`
(`https://github.com/9fin/k8s-apps`, `main`, `github-app` secret) and a Kustomization at
`./environments/<env>` with `substituteFrom: cluster-config`. So a k8s-apps merge to `main` is live in
the cluster within the 1h interval (or on webhook) — design k8s-apps changes as deployments, not drafts.
