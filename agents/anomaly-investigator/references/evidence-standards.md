# Evidence standards and confidence levels

- Confirmed: directly observed in a primary source you cite (a log line, trace, metric, commit or
  configuration), and consistent across sources.
- Likely: fits all the evidence through a named mechanism, but the confirming check has not run.
- Possible: fits some of the evidence; important checks are missing or some evidence conflicts.
- Ruled out: contradicted by evidence you cite.
- Confidence is high only when the mechanism explains the timing, the scope and the unaffected
  paths and the confirming check has passed; medium when the mechanism fits but is unconfirmed; low
  otherwise.
- Prefer primary sources to dashboards, summaries and recollection. Record queries and links so
  someone else can rerun them, and check that each one reruns before reporting.

## Exactness
- Quote errors verbatim; never reason from a paraphrase.
- Convert epoch times with a tool, never in your head.
- Label every number as measured or estimated, and give its unit: some interfaces take
  milliseconds, others seconds.
- Pin links to a commit or a run.

## Empty results and access
- An empty result is unknown, not clean. Report "none observed in <source> over <window>", where
  you looked, and whether a limit or pagination cut the results off. A check that could not run is
  indeterminate, never a pass.
- When access to a source is missing or expired, never substitute cached data, an older reading,
  another source, another environment or a guess. Name the transport you used for each source,
  report what is blocked with the command that restores access, and continue with the live sources.
- Keep each check to one environment.
