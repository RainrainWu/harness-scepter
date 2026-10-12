---
name: k8s-flux-validation-and-nine-lint
description: 9fin/k8s-flux has no CI, pre-commit or pinned toolchain, and `nine lint` exits 1 on it pre-existing because .github holds no workflows — validate by borrowing k8s-apps' mise binaries
metadata:
  type: reference
  repo: k8s-flux
---

`9fin/k8s-flux` has no `CLAUDE.md`, `.pre-commit-config.yaml`, `mise.toml` or repo-local
workflows — the gate is an org-level ruleset plus CODEOWNERS. Nothing renders or
schema-validates manifests.

**`nine lint` exits 1 here regardless of your change:** `could not read files in
".../.github/workflows": no such file or directory`. `.github/` holds only `CODEOWNERS` and
`renovate.json` (still true 2026-09-25), so it fails identically on `main` and on any worktree.
Compare exit codes against the unmodified primary clone before reporting a lint failure; do not
try to fix it.

**For real signal, borrow the binaries `9fin/k8s-apps` pins** — resolve each with `mise which`
and invoke by absolute path against the k8s-flux worktree: `kustomize build`, then
`envsubst -no-unset` with `stage` (`staging`/`production`) and `services_branch`
(`main`/`production`) set — the two `postBuild` vars the cluster ConfigMaps supply — then
`flux-schema validate`. Install nothing into k8s-flux. The envsubst shadowing trap in
[[k8s-apps-gate-traps]] applies, since these are the same binaries.
