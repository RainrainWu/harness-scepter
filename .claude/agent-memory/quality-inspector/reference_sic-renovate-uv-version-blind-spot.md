---
name: sic-renovate-uv-version-blind-spot
description: search-infra-connector pins uv in two places and Renovate only sees one — the Dockerfile image tag climbs on its own (0.13.0 since #426) while seven workflows' uv_version action inputs stay frozen on 0.11.x, so CI and the Docker build parse uv.lock with different strictness.
metadata:
  type: reference
  repo: search-infra-connector
---

`uv` is pinned in two places that drift apart by construction:

- `docker/Dockerfile.ingestion`'s `COPY --from=ghcr.io/astral-sh/uv:X.Y.Z` — the only Dockerfile
  reference, bumped by Renovate every release (0.13.0 since #426, merged 2026-10-12).
- `uv_version:` inputs to `9fin/gha-python/setup-python-uv@v1` — 13 pins across 7
  `.github/workflows/*.yml` files, all 0.11.7 or 0.11.14 on 2026-10-12. A **plain string** that
  Renovate's docker/regex managers do not parse, so it never opens a PR for it.

`pyproject.toml` has no `[tool.uv] required-version` and the Makefile invokes bare `uv` from
`PATH`, so nothing else constrains or cross-checks the two.

**Why it matters:** uv 0.12.1 switched to a stricter canonical TOML lockfile parser by default, so
CI (0.11.x) and the Docker build (0.12+) parse `uv.lock` with different strictness — a lockfile edit
passing `uv sync` in CI is not guaranteed to pass the Docker build's `uv sync --frozen`, or vice versa.

**How to apply:** on any `ghcr.io/astral-sh/uv` Renovate PR here, report whether the CI pins moved —
as a pre-existing condition, not something a mechanical bump PR should absorb. The fix (a Renovate
custom-manager regex for `uv_version:`, or dropping the redundant pin) is a repo-owner follow-up.
Re-count pins with `git grep -n "uv_version: 0" origin/main -- .github`.
