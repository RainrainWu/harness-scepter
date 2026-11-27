# Signals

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
