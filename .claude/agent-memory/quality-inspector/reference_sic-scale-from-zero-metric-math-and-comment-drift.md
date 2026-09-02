---
name: sic-scale-from-zero-metric-math-and-comment-drift
description: search-infra-connector RTV-1239 (huge-document ECS consumer) — the visible+not_visible metric-math pattern that safely protects in-flight SQS work from scale-to-zero, and a reminder to check a diff's own "restores X" claim against origin/main before trusting it.
metadata:
  type: reference
  repo: search-infra-connector
---

**Scale-in-to-zero on a single-message SQS-drained ECS service: sum `visible + not_visible`,
not just `visible`.** A CloudWatch metric-math alarm (`ApproximateNumberOfMessagesVisible` +
`ApproximateNumberOfMessagesNotVisible`, each `Maximum`/300s) that fires `ExactCapacity=0`
only when the **sum** is `< 1` cannot be tricked by a long-running message: the sum tracks
whether the message still *exists* in the queue at all, not which of the two mutually
exclusive states it is currently in. A visible-only alarm would read 0 while a task has a
message in flight (it's NotVisible, not Visible) and scale the task away mid-processing.
`treat_missing_data = breaching` on this alarm is required too — a genuinely empty, inactive
queue stops emitting *both* metrics, and `notBreaching`/`missing` would leave the alarm stuck
INSUFFICIENT_DATA, never scaling to zero. The wake alarm (visible-only, `>= 1`, period 60,
1 evaluation, `treat_missing_data = notBreaching`) is the intentional asymmetry: waking is
opportunistic (false wake just costs one idle task-minute), scaling in is not (a false
scale-in loses in-flight work), so it needs the stricter missing-data treatment.

**A PR-description "restore ECS task to 1 vCPU / 8192 MB" claim was already true on
`origin/main` before the branch existed** — `git diff --cached` showed no line-level change
to the `ecs_task_cpu`/`ecs_task_memory` variable defaults, and `git show origin/main:...`
confirmed the same 1024/8192 defaults pre-branch. The mitigation this sentence describes
almost certainly happened in an earlier, already-merged PR (or via an out-of-band console
change now reconciled). Not a defect — just don't credit the diff under review with an
action it didn't take; check the base ref before writing it up as "this PR restores X."
