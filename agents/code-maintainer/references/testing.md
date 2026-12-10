# Testing

Read when adding or judging tests.

- A regression test for every bug fix: it fails before the fix and passes after. When an existing
  test encoded the defect, repair that test instead of adding new cases.
- Deterministic tests: no uncontrolled dependence on time, order, randomness or the network. A flaky
  test is a bug to fix, not a test to retry.
- Test behavior, not implementation: assert on outcomes and contracts, so refactors do not break
  tests.
- Assert on return values, or on the exception and its context, never on log output.
- Expected values never come from the code under test; build fixtures independently of it.
- Keep tests few and dense: share fixtures and constants instead of many near-identical cases, and
  do not test that harmless code does nothing.

## Choosing the kind of test

- Behavior that crosses modules: prefer integration or end-to-end tests to unit tests. Keep unit
  tests for pure logic with many cases.
- Output that is hard to assert piece by piece (rendered text, generated code, a full payload): use
  a golden or snapshot test, and review every snapshot change as a behavior change; never update
  snapshots blindly.
- Parsers, serializers and pure functions with clear invariants (round trip, idempotence,
  ordering): use a property-based test with the repository's own library, such as Hypothesis or
  fast-check. One property replaces many near-identical examples.
- In review mode, when the repository already has a mutation testing tool configured (such as
  mutmut, Stryker or PIT), run it on the changed code and report the surviving mutants. Never add
  one unasked.

## Running tests

- Run tests through the project's own commands, scoped to what changed first, then the full suite the
  project expects before handing off.
- When you call pytest directly, run `pytest` or `uv run pytest`, never `python -m pytest`, which
  also puts the current directory on the import path.
- Include integration and live tests that need cloud credentials when those credentials are
  available in the environment; otherwise list them as skipped, with the reason.
- For behavior that tests cannot pin down (prompts, ranking, performance), compare against the main
  branch on the same inputs and report the difference.

Pitfalls:
- Retrying or skipping flaky tests instead of fixing them.
- Trusting a green build that never exercised the change.
