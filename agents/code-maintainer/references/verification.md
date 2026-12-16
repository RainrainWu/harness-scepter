# Verification

Type: Method

Read before running the project's checks and tests, and before judging their results.

## Steps

1. Run tests through the project's own commands, scoped to what changed first, then the full suite
   the project expects before handing off. When you call pytest directly, run `pytest` or
   `uv run pytest`, never `python -m pytest`, which also puts the current directory on the import
   path.
2. Include integration and live tests that need cloud credentials when those credentials are
   available in the environment; otherwise list them as skipped, with the reason.
3. Run the project's own format, lint and type-check commands. A change passes only on the same
   combined check that continuous integration runs; one tool passing on its own is informational.
4. In review mode, when the repository already has mutation testing configured, run it on the
   changed code and report the surviving mutants, because they show what the tests miss. Never add
   it unasked.

## Reading results

- The change was actually exercised; a green build that never ran the change proves nothing.
- A flaky test is a bug to fix, not a test to retry.
