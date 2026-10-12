---
name: sic-tfvars-is-a-python-config-source
description: search-infra-connector's top-level terraform/env/*/config.tfvars is parsed at Python import with a bare split("="), so blank lines and # comments crash the service, the file cannot be self-documenting, and Terraform's "undeclared variable" warning invites a prod-breaking deletion.
metadata:
  type: reference
  repo: search-infra-connector
---

# `terraform/env/*/config.tfvars` is a Python config source, not just a var file

`TerraformGateway.get_tfvars` (`src/externals/terraform.py`) reads the **top-level root's** tfvars
line-by-line, `key.upper()`s it, strips quotes, and `ConfigGateway.__init__` splats the result
into `BaseSettings`. Nothing else in the repo does this —
`document_ingestion_infra/env/*/eu-west-1/config.tfvars` is Terraform-only.

**The deletion rule.** `model_config = SettingsConfigDict(env_file=".env", extra="ignore")`, so a
tfvars key with **no** matching `ConfigGateway` field is silently ignored and free to delete. A
key whose upper-cased name *is* a bare field with no `Field(default=…)` is load-bearing:
removing it is a pydantic `Field required` **at import**, i.e. the ECS task dies on start, not at
first use. Derive it per key from `src/config.py` — never from whether `terraform/variables.tf`
declares the variable. **The two are fully decoupled**: several keys are undeclared in Terraform yet
required in Python (re-count per review — #424 added four `sqs_queue_url_elasticsearch_ingestion*`
keys), and Terraform only *warns* ("Value for undeclared variable"). So
tflint and terraform actively invite the deletion that breaks prod.

**The parser cannot take a comment or a blank line.** `variable.split("=")` has no `maxsplit` and
unpacks to exactly two names, so `"# note\n"` and `"\n"` both raise
`ValueError: not enough values to unpack`. A maintainer adding an explanatory header to the file
crashes the service, and any warning about this coupling therefore cannot live *in* the file — it
has to live in `terraform/CLAUDE.md`, where as of 2026-09-15 it lives nowhere.

**`make test` only ever proves staging.** `ENVIRONMENT` defaults to `"staging"`, so the prod file
is never parsed by any local or CI run and a prod-only tfvars defect surfaces first on deploy —
verify the two files carry identical key sets by hand. Conversely a green `make test`
*collection* is real evidence for staging: `tests/conftest.py` transitively builds
`DEFAULT_CONFIG`, so a bad staging tfvars is a collection error, never a test failure.

See [[search-infra-connector-inspection-guide]].
