---
name: rds-storage-alarm-coupling
description: An allocated_storage change in 9fin/tfm-aws-rds-postgres is three settings at once - real disk, the free-storage alarm threshold, and the gp3 IOPS tier - and since v1.9.5 that applies to replicas too, so a formerly-inert replica value now resizes a disk. Includes the 400 GiB restripe and the alarm shape that decides whether it pages.
metadata:
  type: reference
  repo: chat-retrieval
---

`allocated_storage` is **three settings wearing one name**. A reviewer who reads only the root diff
sees a disk bump and misses the other two. Verified at `v1` = `4d01876` (v1.9.5) on 2026-08-31;
`v1` is a *moving* annotated tag and has moved twice (`ca312c6` → `8c21fef8` → `4d01876`), so deref
it before trusting any earlier review. Companion: [[tfm-aws-rds-postgres-parameter-group-facts]].

**The three readers of `var.allocated_storage`** (nothing in `__outputs.tf`, `kms.tf`,
`security_group.tf`, `rds-proxy.tf`):
1. `rds.tf` — `allocated_storage = var.allocated_storage`, the real volume size.
2. `__locals.tf` — `free_storage_threshold = allocated_storage * 1 GiB * 0.15`.
3. `__locals.tf` — `iops_baseline_gp3 = allocated_storage < 400 ? null : 12000`, feeding `iops`.

**⚠️ Reader 1 changed in v1.9.5 and inverts older guidance.** It used to be
`var.replicate_source_db == null ? var.allocated_storage : null`, so a replica discarded the value
and it was pure alarm/IOPS input. PLA-246 removed that ternary. Because `v1` floats, **a replica
module block that was passing the primary's size as a harmless no-op now really resizes that
replica on the next apply, with no code change to review.** Check the plan, not the diff.

`chat-retrieval` has two exposed pairs: `terraform/chat` (`rds.tf:53`) and `terraform/evaluation`
(`rds.tf:51`) each pass `var.db_allocated_storage` to the replica. Evaluation is `400` in both envs
— exactly the restripe boundary below.

**Crossing 400 GiB is a different class of operation.** RDS PostgreSQL stripes 1 volume below
400 GiB and 4 volumes at 400+, and at that boundary "Amazon RDS doesn't use the Elastic Volumes
feature. Instead, Amazon RDS provisions new volumes and transparently moves the data ... can take
several hours to complete, while the RDS instance remains in the `Modifying` state." Below it a
resize is an EBS-layer no-op taking minutes. `apply_immediately` defaults `true`, so *you* pick the
hour — AWS explicitly says schedule it off-peak.

**The alarm shape decides whether this pages anyone.** `free_storage_space_too_low` is
`enabled = true`, Average over 2 x 300 s, **no `datapoints_to_alarm`** and **no
`treat_missing_data`** (so CloudWatch default `missing`). Ten minutes under threshold and it fires;
a metric gap does *not*. In prod (`120164740782`) the topic's only subscriber is
`sns-api.chatbot.amazonaws.com` — Slack, **not** PagerDuty — and `ok_actions` are wired, so a
transient breach self-heals with a recovery message. Weigh false-alarm cost accordingly.

**Do the arithmetic before approving a bump**: new threshold is `0.15 x new size`. It must sit below
*current* free space or the alarm goes red the instant the apply lands, hours before the new
capacity does. That caps the safe target at `free_GiB / 0.15`.
`alarms.free_storage_space_too_low.threshold` is a real escape hatch (`== 0 ? computed : literal`)
if you need to pin it for one apply.
