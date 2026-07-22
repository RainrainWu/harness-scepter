---
name: es-user-role-registration-checklist
description: Cross-file set of places to touch when adding an Elasticsearch role + bot user in search-infra-connector's top-level terraform/ root
metadata:
  type: reference
  repo: search-infra-connector
---

Adding a new ES role + dedicated user in the **top-level** `terraform/` root (deployed per-env by `deploy-{staging,prod}.yml` against `var.es_endpoint`, so it lands in BOTH ES clusters):

1. `terraform/es_roles.tf` — `resource "elasticstack_elasticsearch_security_role"` with `cluster = [...]` and `indices { names/privileges }` blocks. No role-mappings are used; users attach roles directly.
2. `terraform/es_users.tf` — `resource "elasticstack_elasticsearch_security_user"` with `username`, `password = data.aws_ssm_parameter.<x>.value`, `roles = [<role>.name]`.
3. `terraform/secrets.tf` — `data "aws_ssm_parameter" "es_password_<x>"` pointing at `/elasticsearch/PWD_<NAME>_TF`.
4. Username: newest siblings (data_eng_ingestor_bot, doc_team_experiment) use `var.es_username_<x>` declared in `terraform/variables.tf` and set (identical value) in BOTH `env/staging/config.tfvars` and `env/prod/config.tfvars`. Older ones hardcode (global_qa_bot) or use a `local` (chat_retrieval).

**Naming convention (hard):** every TF-managed resource carries a suffix — role names use snake_case `_tf` (`content_ingestor_tf`), usernames use kebab `-tf` (`data-eng-ingestor-bot-tf`; exception `webapp_ro-tf`). SSM PWD params use `_TF`.

Validation gate: `make pre-commit` only (terraform_fmt/tflint/trivy; trivy is scoped to document_ingestion_infra/ + document_ingestion_scheme/, not this root). Related: [[scheme-registration-checklist]].
