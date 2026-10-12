---
name: inherit-paved-road-module-defaults
description: In 9fin Terraform roots, inherit the paved-road module's defaults (e.g. its RDS parameter group) rather than overriding them locally
metadata:
  type: feedback
  repo: chat-retrieval
---

Don't pass local overrides to a `9fin/tfm-aws-*` module for something the module already
manages. On PR #1414 (AIH-373) the repo owner rejected a `parameters = [{ rds.force_ssl = "1" }]`
block on `tfm-aws-rds-postgres` with: *"We are happy to inherit params group from parent
module, that would be the best practice from platform team."*

**Why:** the platform team owns the paved-road defaults; a root-level override forks them and
drifts. It also broke consistency with `terraform/chat/rds.tf` and `terraform/evaluation/rds.tf`,
neither of which sets `parameters`.

**How to apply:** before adding any argument to a `tfm-aws-*` module call, check what the
sibling roots in the same repo pass — if none of them set it, don't. If the override exists to
enforce something, verify the inherited value first (engine/family default, module default);
the pin is usually redundant. Only override with a stated, reviewed reason.
