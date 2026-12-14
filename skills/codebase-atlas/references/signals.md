# codebase-atlas signals

What to measure, per area from the topology, with the repository's own history and tools. Read
this before the code-maintainer task, and pass it along. Default window: the last six months.

## Per area

- Hotspots: files that change often and are complex, ranked by both together, because either
  alone misleads. Changes from `git log --since=<window> --name-only`; complexity from the
  project's own check, or size and nesting depth when it has none.
- Test gaps in hotspots: no matching tests, or low coverage when a coverage report exists.
- Irreversible side effects (deleting data, schema migrations, payments, access control) with no
  end-to-end test, even when the code rarely changes.
- Flaky tests: failed then passed on a rerun in continuous integration, or marked to skip or retry.
- Aging TODOs and FIXMEs: `git grep`, dated with `git blame`; older than the window is aging.
- Dead code, duplicated logic and inconsistent error handling (broad catches, swallowed errors),
  judged by the repository's own conventions and tooling.
- Lint and type-check warnings and suppression comments from the project's own commands, with
  their trend over the window.
- Coupling: files in different areas that keep changing in the same commits, from `git log`.

## Repository-wide

- Static checks that stop problems before review, read from configuration and continuous
  integration workflows: type checking at the checker's strictest setting unless the repository
  records why not; a formatter and custom lint rules for recurring patterns; a dead-code check,
  the language's own when it has one. A missing check counts even with no current violation,
  because it is what lets the next one in.
- Continuous integration duration: the median of the last four weeks against the four before.
