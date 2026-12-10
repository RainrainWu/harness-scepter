# codebase-health signals

What to look for, and how to measure it with the repository's own history and tools. Read this
before sending either task, and pass each agent the signals it measures.

Default window: the last six months of history.

## Code level

- Hotspots: files that change often and are complex. Count the changes per file with
  `git log --since=<window> --name-only`, measure complexity with the project's own complexity
  check, or by size and nesting depth when it has none, and rank by the two together.
- Test gaps in hotspots: hotspot files with no matching tests, or with low coverage when the
  project produces a coverage report.
- Irreversible side effects without end-to-end tests: code that deletes data, migrates schemas,
  handles payments or changes access control, with no end-to-end test covering it. It counts even
  when it rarely changes.
- Flaky tests: tests that failed and then passed on a rerun in the continuous integration history,
  and tests marked to skip or retry.
- Aging TODOs and FIXMEs: find them with `git grep`, and date each one with `git blame`; those older
  than the window count as aging.
- Dead code: unused functions, files and feature flags, found with the project's own tooling or by
  searching for references.
- Duplicated logic: near-identical code in more than one place, found with the project's own
  duplication check or by searching for repeated blocks.
- Inconsistent error handling: broad catches, swallowed errors, and different handling of the same
  failure, measured against the repository's own conventions.
- Lint and type-check warnings: run the project's own lint and type-check commands, and count the
  warnings and suppression comments, with their trend over the window.

## Static analysis coverage

Whether the checks that stop problems before review exist, not how many warnings they raise. Read
each from the repository's own configuration and its continuous integration workflows.
- Type checking: present, in strict mode, and run in continuous integration.
- Lint and format: a formatter enforced in continuous integration, and custom lint rules for the
  repository's own recurring patterns.
- Dead code: a tool that finds unused exports and unreachable modules, such as the language's own
  or one like vulture or knip, run in continuous integration.

A missing check is a finding even with no current violation: it is what lets the next one in.

## Structural

- Module boundary violations: imports or calls that cross the layers the repository documents or
  clearly follows.
- Dependency cycles: cycles in the import graph, found with the language's own analysis tools.
- Missing boundary rules: no import-boundary or dependency rules between modules, such as
  import-linter, dependency-cruiser or ArchUnit, run in continuous integration.
- Coupling between areas that should be independent: files in different areas that keep changing
  in the same commits, from `git log`.
- Drift from the recorded architecture: differences between the architecture documents and
  decision records, and the code as it is.

## Delivery

- Build and continuous integration duration trends: compare the median duration over the last four
  weeks with the four weeks before, from the project's own run history.
