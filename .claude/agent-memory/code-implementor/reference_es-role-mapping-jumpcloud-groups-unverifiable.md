---
name: es-role-mapping-jumpcloud-groups-unverifiable
description: search-infra-connector ES role mappings match JumpCloud groups, but no JumpCloud group inventory exists in any repo in this workspace — 9fin/repos gh-teams is GitHub only, so a group name can only be confirmed out-of-band.
metadata:
  type: reference
  repo: search-infra-connector
---

`terraform/document_ingestion_infra/es_kibana_role_mappings.tf` matches on `realm.name = "jumpcloud"` plus a `groups` value. A mapping naming a group that does not exist in JumpCloud silently matches nobody — no plan/apply error.

There is nothing in the workspace that can confirm a JumpCloud group exists. `grep -rni jumpcloud` across `search-infra-connector` hits only the two `es_kibana_*.tf` files and one Makefile echo. `9fin/repos/terraform/gh-teams/__locals.tf` enumerates `ddep-team-*` names, but those are **GitHub** teams provisioned by that Terraform — a different system, and it has been renamed independently of JumpCloud at least twice.

**How to apply:** when adding or renaming a role mapping, say plainly in your report — and in one Summary bullet on the PR — that the group name is unverified in-repo. Do not treat `gh-teams/__locals.tf` as evidence, and do not probe live JumpCloud or ES.
