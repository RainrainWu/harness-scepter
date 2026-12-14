# codebase-atlas heatmap

How to rate each area. Read this before scoring.

- High: untested irreversible side effects (deleting data, schema migrations, payments, access
  control) however rarely the code changes; a hotspot with a test gap; or coupling that keeps
  breaking another area.
- Medium: frequent changes with tests in place; aging TODOs, flaky tests or rising warnings; a
  missing static check whose problems already recur there; an edge across a documented boundary
  or a dependency cycle.
- Low: everything else.
- When the evidence splits between two levels, take the higher.
- An area about to change rises one level, at most to high.
- Review effort: high → max, medium → xhigh, low → high. Give each area its reasons, each naming a
  file or path, and at most three review focus lines: what a reviewer checks first there.
- Trend against last week's heatmap: new, rising, steady or falling; with none, every area is new
  and the report's changes read "first atlas".
