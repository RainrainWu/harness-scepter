---
name: sic-tfvars-doubles-as-python-config
description: In search-infra-connector, terraform/env/*/config.tfvars is also the Python service's settings source, so deleting an "unused" Terraform key can break every test and the ECS service
metadata:
  type: reference
  repo: search-infra-connector
---

`terraform/env/{staging,prod}/config.tfvars` is read at runtime by `TerraformGateway.get_tfvars`
(`src/externals/terraform.py`), which upper-cases every key and feeds the dict into
`ConfigGateway(BaseSettings)` (`src/config.py`). A tfvars key is a Terraform input **and** a
settings field at once.

- Removing a key whose `ConfigGateway` field has **no default** fails collection of the whole test
  suite with `ValidationError: Field required`, and would crash the service at import.
- A key with no `variable` block is normal and safe: Terraform only *warns* about undeclared
  variables from `-var-file` (a bare `-var` errors). So "undeclared and plan still passes" does
  **not** mean "safe to delete" — the long-standing `sqs_queue_url_*` keys survive only because
  their `ConfigGateway` fields carry `Field(default=...)`.
- The parser splits each line on `=` into exactly two names, so these files can hold **no comments
  and no blank lines** — either raises `ValueError`.

Before deleting a tfvars key, grep `src/config.py` for the upper-cased name and check for a
default. Notes about this belong in `terraform/README.md` (tracked) — `.gitignore` excludes
`CLAUDE.md` and `docs/` in this repo, so anything written there exists only on Rain's machine.

Related: [[sic-precommit-needs-uv-sync]].
