---
name: sic-renovate-uv-version-blind-spot
description: search-infra-connector Renovate uv Docker-tag bumps drift from the CI uv_version pins because Renovate only tracks the image-ref syntax, not the workflow input string
metadata:
  type: reference
  repo: search-infra-connector
---

Renovate opens a PR per patch bump of `ghcr.io/astral-sh/uv:X.Y.Z` in `docker/Dockerfile.ingestion`'s
`COPY --from=` line (that's the only Dockerfile pin — `docker/Dockerfile.otel` doesn't reference uv).
As of PR #359 (2026-08-28) that tag was at 0.12.7, having climbed there one patch/minor PR at a
time from 0.12.0 (#306) through 0.12.1/#314, 0.12.2/#322, 0.12.5/#334, 0.12.6/#353.

Meanwhile `.github/workflows/on-pr.yml` (two jobs, lines ~16 and ~41), `deploy-staging.yml:33`,
and `deploy-prod.yml:50` each hardcode `uv_version: 0.11.x` as a plain string input to the reusable
`9fin/gha-python/setup-python-uv@v1` action. Renovate's regex/docker managers don't parse that
string as a version reference the way they parse an image tag, so **it never opens a PR for it** —
these pins have quietly drifted ~7 releases behind the Docker image and nobody noticed because CI
stays green (the workflows don't cross-check against the Dockerfile).

**Why it matters:** uv 0.12.1 switched to a canonical/stricter TOML lockfile parser by default
(per the 0.12.0 changelog). CI running 0.11.x and the Docker build running 0.12.x are therefore
parsing `uv.lock` with different strictness — a lockfile edit that passes `uv sync` in CI (0.11.x)
is not guaranteed to pass the Docker build's `uv sync --frozen` (0.12.x), or vice versa. No incident
observed yet as of this writing; flagged as a should-fix, not a blocker, on individual patch-bump PRs.

**How to apply:** on any future `ghcr.io/astral-sh/uv` Renovate PR here, check whether the CI
`uv_version` pins have also moved recently. If the gap keeps widening, the real fix is a Renovate
custom-manager regex for the `uv_version:` workflow env vars (or dropping the redundant pin and
letting `setup-python-uv` read the Dockerfile's tag) — that's a repo-owner follow-up, not something
a single dependency-bump PR should absorb. Cross-ref [[reference_search-infra-connector-inspection-guide]].
