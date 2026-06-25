# Test Cases

Covers adding, updating, or deleting unit tests, integration tests, and performance tests, plus related fixtures, helper functions, static test files, Makefile test targets, and CI test steps.

---

## Workflow

### Step 1 — Understand scope & requirements
Identify what test changes are needed and why. Clarify: are tests being added, updated, or deleted? Which test levels are involved (unit / integration / performance)? Are trigger changes (Makefile targets, CI steps) also in scope?

### Step 2 — Check current test package, helpers, fixtures & patterns
Read the existing test suite before writing anything. **Find the closest existing test of the same kind and treat it as the template.**

- Test framework and runner in use (pytest, jest, vitest, unittest, locust, k6, …).
- Shared fixtures and helpers — `conftest.py`, setup files, factory functions, mock builders.
- Marker conventions — e.g. `@pytest.mark.integration`, `@pytest.mark.slow`, skip conditions.
- Directory layout — how test files mirror the source tree, naming conventions.
- Static test files (fixtures data, golden files, sample payloads) — where they live and how they're loaded.
- Makefile test targets and CI steps — how unit vs integration vs performance tests are invoked separately.

Cross-check that the pattern you're following is consistent with the area being tested, not just the repo generally.

### Step 3 — Verify test package usage against source or docs
For any test utility, mock library, or assertion style involved, verify usage at the **exact version pinned in the repo**.
- Use `WebSearch`/`WebFetch` freely; check the library's own docs, not training-data knowledge.
- For internal 9fin test utilities or shared test packages (CodeArtifact), read the source directly — never invent APIs.
- Note in the output what was verified publicly vs internally.

### Step 4 — Build a todo list
Before writing anything, produce an ordered checklist: every test file, fixture, helper, static asset, Makefile target, and CI step that changes, and why. Do not start implementing until the list is complete.

### Step 5 — Implement one by one
Work through the todo list in order.
- **Unit tests** — mock external dependencies at sensible boundaries; never hit real services. Mirror source tree structure.
- **Integration tests** — apply the repo's integration marker convention. Do not run them unless Rain explicitly asks.
- **Performance tests** — follow existing tooling (locust, k6, etc.) and scenario structure. Do not trigger load against real envs.
- **Fixtures / helpers** — add to shared `conftest.py` or the established helper module; don't duplicate across test files.
- **Static test files** — place in the established directory; load via the established utility, not ad-hoc open() calls.
- **Makefile targets** — declare `.PHONY`; keep unit and integration targets separate. Match existing target naming.
- **CI steps** — extend existing test jobs rather than adding new ones unless unavoidable; scope triggers correctly.

### Step 6 — Comprehensive review
1. All new tests pass locally (`make test` or equivalent).
2. No test leaks state — each test is independent and leaves no side effects.
3. Shared fixtures/helpers are not duplicated across files.
4. Integration tests are properly marked and excluded from the default unit-test run.
5. Static test files are committed and loaded correctly.
6. Makefile targets and CI steps invoke the right test scope — no accidental widening.
7. Deleted tests leave no orphaned fixtures, helpers, or static files.
