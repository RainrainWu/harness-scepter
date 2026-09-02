---
name: tfm-rds-postgres-replica-contract
description: tfm-aws-rds-postgres used to null allocated_storage on replicas - that was removed in v1.9.5, so the same input now really does resize a replica's disk as well as moving its alarm and flipping gp3 IOPS.
metadata:
  type: reference
  repo: chat-retrieval
---

**This behaviour inverted on 2026-08-31 — re-verify before reusing any older review.** `v1` is a
moving annotated tag (see [[tfm-moving-major-tag]]) and now derefs to `4d01876` (v1.9.5). Commit
"fix(PLA-246): allow RRs to apply changes to allocated_storage" deleted the replica ternary in
`rds.tf`:

```
-  allocated_storage     = var.replicate_source_db == null ? var.allocated_storage : null
-  max_allocated_storage = var.replicate_source_db == null ? var.max_allocated_storage : null
+  allocated_storage     = var.allocated_storage
+  max_allocated_storage = var.max_allocated_storage
```

**Current contract (verified at `v1` = `4d01876`).** `allocated_storage` is passed unconditionally,
so on a replica it now drives three things at once — the real disk, the alarm, and the IOPS tier:

- the replica's actual volume size and, via `max_allocated_storage`, its storage autoscaling;
- `free_storage_threshold = allocated_storage * 1 GiB * 0.15` (`__locals.tf`);
- `iops_baseline_gp3 = allocated_storage < 400 ? null : 12000`, feeding `iops` (also unconditional).

The old inconsistency this fixes: a replica could be sent `iops = 12000` while its real disk stayed
under the 400 GiB gp3 threshold. Disk and IOPS now move together.

**Why it still needs care — the change lands without a code change.** Because `v1` floats, any repo
that was passing the primary's size to a replica module *as a harmless no-op* now genuinely resizes
that replica on its next apply. In `chat-retrieval` both pairs do exactly that: `terraform/chat`
(`rds.tf:53`) and `terraform/evaluation` (`rds.tf:51`) each hand `var.db_allocated_storage` to the
replica. Evaluation is pinned at `400` in both envs — precisely the boundary where RDS stops using
Elastic Volumes and restripes onto 4 volumes, hours in `Modifying`, with `apply_immediately`
defaulting to `true`. Read the plan on those roots rather than assuming a no-op.

A replica's disk is still independent of its source in RDS and does not follow it, so a replica that
should differ from the primary still needs its own variable rather than sharing one.

Also replica-conditional in `rds.tf`: `backup_retention_period` is forced to `0` on a replica, and
`create_master_password` is skipped. `storage_throughput` remains unexposed — adding it is a
coordinated release across the ~18 repos consuming this module, not a local edit.
