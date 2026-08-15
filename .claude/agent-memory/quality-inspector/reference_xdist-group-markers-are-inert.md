---
name: xdist-group-markers-are-inert
description: pytest.mark.xdist_group markers in tests/integration are currently no-ops in this repo — no CI invocation passes -n/--dist, confirmed in Makefile and both on-pr.yml and document-ingestion-infra-deploy-staging.yml.
metadata:
  type: reference
  repo: search-infra-connector
---

`pytest-xdist` is a declared dev dependency (`pyproject.toml`) and several integration tests carry `@pytest.mark.xdist_group("primary_test")` / `("primary_tenant")` (e.g. `TestIngestionE2EJourney`, `TestPartialUpdateE2E`, `TestIndexSchemaOperationsE2E` in `tests/integration/test_elasticsearch_ingestion.py`), but as of 2026-08 no invocation anywhere passes `-n`/`--dist`:

- `Makefile` — `test`/`test-integration` targets run bare `uv run pytest tests -m ...`.
- `.github/workflows/on-pr.yml` — `make test` (unit only).
- `.github/workflows/document-ingestion-infra-deploy-staging.yml` (`integration-test-staging` job) — `uv run pytest tests/integration -m integration -v -s`, single job, no matrix.

So these markers are forward-looking documentation of grouping intent, not active safety nets — serial execution (no worker parallelism, no CI job matrix) is what actually prevents test-vs-test races on shared scheme resources today. Don't flag a *missing* xdist_group marker as a live concurrency bug; do flag it as a style/consistency gap if a new test mutates shared per-scheme state without one, since correctness will matter the day someone flips on `-n auto` for speed.

**Re-verified 2026-08-14:** still true — `grep -rn "\-n auto\|--dist\|xdist" Makefile .github/workflows/ pyproject.toml` hits only the `pytest-xdist` dependency declaration, never an invocation. Beware second-hand claims that these markers are "load-bearing serialization"; they are not, and an analysis that assumes so will over-value them when weighing test-isolation designs. What actually delivers isolation today is serial execution plus each test's own baseline restore (see [[es-integration-bot-privileges]]).
