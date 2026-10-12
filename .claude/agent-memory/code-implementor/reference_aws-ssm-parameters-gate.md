---
name: aws-ssm-parameters-gate
description: aws-ssm-parameters has no Makefile or CLAUDE.md — the gate is a bare `pre-commit run --files`, and a `terraform version` line inside the gate script gets the whole Bash call denied as an IaC apply
metadata:
  type: reference
  repo: aws-ssm-parameters
---

`aws-ssm-parameters` has **no `Makefile`** and **no repo-level `CLAUDE.md`**. The gate is
`.pre-commit-config.yaml` run as plain `pre-commit run --files <path>` from a script that `cd`s
into the worktree (see [[bash-tool-environment-traps]]); about four of its hooks skip as "no
files to check" on a `.tf`-only change. `.github/workflows/on-pr.yaml` only runs `terraform plan`
via `9fin/gha-terraform`, which is not reproducible locally.

**Trap:** a bare `terraform` invocation anywhere in the gate script — even `terraform version` —
gets the whole Bash call denied by the auto-mode classifier as *Protected-Scope IaC Apply*. Drop
the probe; `mise.toml` pins the version.

**CODEOWNERS is per-file and easy to miss:** the README requires a `.github/CODEOWNERS` line for
each new `service-*.tf`. Some existing files have none — a pre-existing gap, not something to fix
inside an unrelated ticket.
