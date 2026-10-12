---
name: sic-scale-from-zero-metric-math-and-comment-drift
description: The visible+not_visible metric-math pattern that safely protects in-flight SQS work from scale-to-zero on an SQS-drained ECS service, and the deliberate wake/scale-in asymmetry it depends on. Reviewed on search-infra-connector PR #362 (RTV-1239, closed unmerged) — nothing on main uses it yet.
metadata:
  type: reference
---

Applies to any proposal to scale an SQS-drained ECS service to zero; first seen in
search-infra-connector #362 (closed unmerged, so no such alarm exists on `main` today).

**Scale-in-to-zero: sum `visible + not_visible`, not just `visible`.** A CloudWatch metric-math
alarm (`ApproximateNumberOfMessagesVisible` + `ApproximateNumberOfMessagesNotVisible`, each
`Maximum`/300s) firing `ExactCapacity=0` only when the **sum** is `< 1` cannot be tricked by a
long-running message: the sum tracks whether the message still *exists*, not which of the two
mutually exclusive states it is in. A visible-only alarm reads 0 while a task has the message in
flight (NotVisible) and scales the task away mid-processing.

`treat_missing_data = breaching` is required on that alarm — a genuinely empty, inactive queue stops
emitting *both* metrics, and `notBreaching`/`missing` would leave it INSUFFICIENT_DATA forever.

**The wake alarm's asymmetry is intentional**: visible-only, `>= 1`, period 60, 1 evaluation,
`treat_missing_data = notBreaching`. A false wake costs one idle task-minute; a false scale-in loses
in-flight work, so only the scale-in side needs strict missing-data treatment. Don't "fix" the wake
alarm to match.
