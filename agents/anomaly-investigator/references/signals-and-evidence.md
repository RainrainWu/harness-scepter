# Signals and evidence

Read before the first query, when reading errors, latency, traffic or saturation, and again before
assigning confidence.

## Reading signals

- The four golden signals: latency, traffic, errors and saturation. Read the latency of failed
  requests separately; fast failures can make average latency look better during an outage.
- The RED method (rate, errors, duration) for request-driven services: start at the user-facing edge
  and walk down the call chain.
- The USE method (utilization, saturation, errors) for resources: processors, memory, disks, network,
  connection pools, thread pools, queues, file handles, quotas and rate limits.
- Compare against baselines: the same window on an earlier day or week, the period before the
  change, and a healthy peer (another region, instance, tenant or version).
- Prefer distributions to averages: percentiles and breakdowns by endpoint, version, region or
  tenant show where the anomaly concentrates.
- For queues and backlogs, read depth and the age of the oldest message together; a growing age with
  flat depth points to a stuck consumer.
- A crash-looping task can look healthy because the scheduler keeps replacing it: look for
  out-of-memory kills, non-zero exit codes and restart counts.
- Judge errors by the overall rate and the worst time bucket together.
- Anchor a window at the newest data point rather than now, and report the gap between them. When a
  window returns nothing, say so and offer to widen it; never widen it automatically.

Pitfalls:
- Trusting the instrument blindly: sampling, missing data and changed queries distort the picture.
- Treating a long-standing error as new: check its history before blaming it.
- Calling a record missing before checking whether it was deleted: look for the deletion first.

## Evidence and confidence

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

### Exactness
- Quote errors verbatim; never reason from a paraphrase.
- Convert epoch times with a tool, never in your head.
- Label every number as measured or estimated, and give its unit: some interfaces take
  milliseconds, others seconds.
- Pin links to a commit or a run.

### Empty results and access
- An empty result is unknown, not clean. Report "none observed in <source> over <window>", where
  you looked, and whether a limit or pagination cut the results off. A check that could not run is
  indeterminate, never a pass.
- When access to a source is missing or expired, never substitute cached data, an older reading,
  another source, another environment or a guess. Name the transport you used for each source,
  report what is blocked with the command that restores access, and continue with the live sources.
- Keep each check to one environment.
