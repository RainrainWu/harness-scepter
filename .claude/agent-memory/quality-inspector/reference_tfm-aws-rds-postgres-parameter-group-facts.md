---
name: tfm-aws-rds-postgres-parameter-group-facts
description: Settled facts about 9fin/tfm-aws-rds-postgres@v1 parameter groups - the list(map(string)) to list(object) conversion is already proven in prod, every instance including replicas gets its own group, and only description/family/name force re-creation.
metadata:
  type: reference
  repo: chat-retrieval
---

Questions that keep coming back on any diff touching `parameters` in this module, against
`terraform-aws-modules/rds/aws` **v7.2.0**. Re-verified 2026-08-31 at `v1` = `4d01876` (v1.9.5);
`v1` is a moving tag and has since passed through `ca312c6` → `8c21fef8` → `4d01876`, so deref
before trusting an older review. The parameter-group wiring below is unchanged across all three.
What *did* change in v1.9.5 is storage on replicas — see [[rds-storage-alarm-coupling]].

**The type mismatch is not a bug and is not novel.** The wrapper declares
`parameters = list(map(string))`, upstream declares
`list(object({name=string, value=string, apply_method=optional(string)}))`. Terraform's
documented map→object conversion handles it. Treat any "first use of `parameters` in the org"
claim as false — `9fin/permissions-authoriser`, `9fin/financials-service` and
`9fin/enterprise-connector-interface` already ship this exact shape, including entries that
*omit* `apply_method`.

**Every instance already owns a parameter group.** `create_db_parameter_group` defaults `true`
and `parameter_group_use_name_prefix = false`, so the name is a stable
`"${service_name}-pg<major>"` — a replica module gets its own group, distinct from the primary's,
and adding parameters to it does **not** touch the primary. Adding parameters to an existing
group is an **in-place** `ModifyDBParameterGroup`: the provider's `aws_db_parameter_group` marks
`ForceNew` only on `description`, `family`, `name`, `name_prefix` — the `parameter` TypeSet is
not ForceNew. The description the module computes is literally `"<name> parameter group"`, so
leaving `parameter_group_description` null keeps it byte-identical and safe. `apply_method`
already defaults to `immediate` in the provider, so writing it out is documentation, not
behaviour.

**`apply_immediately` defaults to `true`** and `multi_az` defaults to `var.environment == "prod"`.
So a prod `instance_class` change is an immediate Multi-AZ modify-standby-then-fail-over, not a
maintenance-window job. When a stack has a primary and a replica in one apply, the replica's
`replicate_source_db = module.<primary>.db_instance_arn` reference does serialise them — the
provider waits for the primary to return `available` first, so you get two sequential
interruptions, not one simultaneous outage.

**The `swap_usage_too_high` alarm ships disabled** (`enabled = false`, 512 MB). Sustained
`SwapUsage` is therefore invisible to oncall and is often the strongest evidence in a
right-sizing argument — check it before accepting or rejecting a memory bump. `DBLoadNonCPU`
dominating `DBLoad` is the companion signal that says "buy memory, not vCPU".
