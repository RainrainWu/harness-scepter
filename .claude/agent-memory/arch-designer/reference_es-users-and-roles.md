---
name: es-users-and-roles
description: Cross-file checklist for adding an Elasticsearch role + bot user in search-infra-connector's top-level terraform/ root
metadata:
  type: reference
  repo: search-infra-connector
---

Adding a new ES role + dedicated user in the **top-level** `terraform/` root (deployed per-env by `deploy-{staging,prod}.yml` against `var.es_endpoint`, so it lands in BOTH ES clusters):

1. `terraform/es_roles.tf` — `resource "elasticstack_elasticsearch_security_role"` with `cluster = [...]` and `indices { names/privileges }` blocks. No role-mappings are used; users attach roles directly.
2. `terraform/es_users.tf` — `resource "elasticstack_elasticsearch_security_user"` with `username`, `password = data.aws_ssm_parameter.<x>.value`, `roles = [<role>.name]`.
3. `terraform/secrets.tf` — `data "aws_ssm_parameter" "es_password_<x>"` pointing at `/elasticsearch/PWD_<NAME>_TF`.
4. **Username source**: newest siblings (`data_eng_ingestor_bot`, `doc_team_experiment`) use `var.es_username_<x>` declared in `terraform/variables.tf` and set (identical value) in BOTH `env/staging/config.tfvars` and `env/prod/config.tfvars`. Older ones hardcode (`global_qa_bot`) or use a `local` (`chat_retrieval`).

**Naming convention (hard)** — every TF-managed resource carries a suffix:
- Role names: snake_case `_tf` (`content_ingestor_tf`).
- Usernames: kebab `-tf` (`data-eng-ingestor-bot-tf`; exception `webapp_ro-tf`).
- SSM PWD params: `_TF`.

**Validation gate**: `make pre-commit` only (`terraform_fmt`/`tflint`/`trivy`; `trivy` is scoped to `document_ingestion_infra/` + `document_ingestion_scheme/`, not this root).

**Two-pipeline decoupling gotcha (rollout ordering)**: the top-level `terraform/` root (ES roles/users) is applied by `deploy-{staging,prod}.yml`, but the integration-test job (`integration-test-staging` in `document-ingestion-infra-deploy-staging.yml`, runs `pytest tests/integration -m integration`) lives in a *different* pipeline with no cross-workflow ordering. So provisioning a new bot AND switching test code to use it in one PR races. Provision-then-switch must be two separate merges/applies. Integration-test creds are fetched from SSM at runtime via the assumed `github-deploy` role — no ES creds live in GHA secrets/env.

**Two-bot / two-client split**: `DEFAULT_ELASTICSEARCH_CLIENT` (searchsync-ingestor-bot-tf / `content_ingestor_tf`) backs `ElasticsearchGateway` (V1 typed path, used only by legacy `externals/serverless.py`). `DEFAULT_ELASTICSEARCH_CLIENT_DOCUMENTS` (data-eng-ingestor-bot-tf / `data_eng_ingestor_tf`) backs `ElasticsearchGatewayV2` (V2 type-agnostic, the real ECS runtime). Integration tests use BOTH: raw `es_cli` (searchsync, does `indices.delete`/`exists`) + GatewayV2 (data_eng, doc CRUD). searchsync-bot SSM param is inconsistent: TF sets user pwd from `/searchsync/ingestion-function/elastic-pass` (secrets.tf) but app reads `/elasticsearch/PWD_SEARCHSYNC_INGESTOR_BOT_TF` (config.py) — don't repeat; new bots use one `/elasticsearch/PWD_<NAME>_TF` in both places.

See also [[ingestion-schemes]] for scheme-side infra.
