# codebase-atlas heatmap

How to rate each area's risk, set the review effort it earns, and compare with last week. Read
this before scoring the areas.

## Risk level

Rate each area high, medium or low from its signals:
- High: untested irreversible side effects (deleting data, schema migrations, payments, access
  control) however rarely the code changes; or a hotspot with a test gap; or coupling with another
  area that keeps breaking it.
- Medium: frequent changes with tests in place; aging TODOs, flaky tests or rising lint and
  type-check warnings; a missing static check whose problems already recur in the area; an edge
  that crosses a documented boundary, or a dependency cycle through the area.
- Low: rarely changed, or changed often with good tests and no irreversible side effects.
- An area about to change rises one level, at most to high: the next changes land there.

## Review effort

The effort a review of a change in that area should run at, read by review tasks:
- high risk → max; medium → xhigh; low → high.
- Add at most three review focus lines per area: what a reviewer should check first there, such
  as an untested migration path or a hotspot file.
- At most three hotspot files per area, ranked by changes and complexity together.

## Trend

Compare each area with the previous heatmap: new, rising, steady or falling. With no previous
heatmap, every area is new and the report says "first atlas".
