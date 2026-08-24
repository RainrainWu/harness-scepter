---
name: xdist-group-markers-are-inert
description: pytest.mark.xdist_group markers in search-infra-connector's integration tests are no-ops — pytest-xdist is a declared dependency but no invocation passes -n/--dist.
metadata:
  type: reference
  repo: search-infra-connector
---

Several integration tests carry `@pytest.mark.xdist_group(...)`, but nothing passes `-n`/`--dist`: the `Makefile` targets run bare `uv run pytest`, `on-pr.yml` runs unit tests only, and the `integration-test-staging` job runs a single un-matrixed `pytest tests/integration`. Re-verified 2026-08-24 — `grep -rnE '\-n auto|--dist|xdist' Makefile .github/workflows/ pyproject.toml` still hits only the dependency declaration.

So the markers document grouping intent; what actually prevents test-vs-test races today is serial execution plus each test's own baseline restore.

**How to apply:** don't flag a *missing* `xdist_group` marker as a live concurrency bug — flag it as a consistency gap if a new test mutates shared per-scheme state, since it will matter the day someone enables `-n auto`. And reject the claim that these markers are load-bearing serialization; it has been asserted and is wrong, and believing it over-values them when judging test-isolation designs.
