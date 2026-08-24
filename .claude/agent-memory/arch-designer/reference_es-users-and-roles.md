---
name: es-users-and-roles
description: Cross-file checklist for adding an Elasticsearch role + bot user in search-infra-connector's top-level terraform/ root, including the SSM password fan-out that breaks the SAM Lambdas.
metadata:
  type: reference
  repo: search-infra-connector
---

The top-level `terraform/` root is deployed per-env by `deploy-{staging,prod}.yml` against `var.es_endpoint`, so a role lands in **both** ES clusters.

1. `terraform/es_roles.tf` — `elasticstack_elasticsearch_security_role` with `cluster` and `indices { names/privileges }`. No role-mappings; users attach roles directly.
2. `terraform/es_users.tf` — `elasticstack_elasticsearch_security_user` with `password = data.aws_ssm_parameter.<x>.value`.
3. `terraform/secrets.tf` — `data "aws_ssm_parameter"` pointing at `/elasticsearch/PWD_<NAME>_TF`. The param itself is created out-of-band, consumed only as a data source.
4. **Username source** — newest siblings use `var.es_username_<x>` declared in `variables.tf` and set identically in both `env/staging/config.tfvars` and `env/prod/config.tfvars`. Older ones hardcode or use a local.

**Naming convention (hard):** role names snake_case `_tf`; usernames kebab `-tf` (exception `webapp_ro-tf`); SSM params `_TF`.

**Validation gate:** `make pre-commit` only. `trivy` is scoped to `document_ingestion_infra/` + `document_ingestion_scheme/`, not this root.

**Rollout ordering trap:** this root is applied by `deploy-*.yml`, but the integration-test job lives in a *different* pipeline with no cross-workflow ordering. So provisioning a new bot and switching test code to use it in one PR races — provision-then-switch must be two merges. Integration-test creds come from SSM at runtime via the assumed `github-deploy` role; no ES creds in GHA secrets.

**Two-bot / two-client split:** `DEFAULT_ELASTICSEARCH_CLIENT` (searchsync-ingestor-bot-tf / `content_ingestor_tf`) backs `ElasticsearchGateway` (V1 typed, used only by legacy `externals/serverless.py`). `DEFAULT_ELASTICSEARCH_CLIENT_DOCUMENTS` (data-eng-ingestor-bot-tf / `data_eng_ingestor_tf`) backs `ElasticsearchGatewayV2`, the real ECS runtime. Integration tests use both. The searchsync bot's SSM path is inconsistent — Terraform sets the password from `/searchsync/ingestion-function/elastic-pass` while the app reads `/elasticsearch/PWD_SEARCHSYNC_INGESTOR_BOT_TF`; don't repeat that, new bots use one `/elasticsearch/PWD_<NAME>_TF` in both places.

## Password fan-out: config.py eager-loads EVERY bot password

`DEFAULT_CONFIG = ConfigGateway()` is built at module import, and each `ES_PASSWORD_*_BOT` field uses a `default_factory` that eagerly calls SSM. So **every** consumer importing config loads **all** bot passwords at cold start, including ones it never uses.

A new `/elasticsearch/PWD_*_TF` param therefore needs SSM read access granted in **two** places:
1. The ECS consumer — `terraform/document_ingestion_infra/aws_iam.tf`.
2. The legacy SAM Lambdas — **per-parameter** `SSMParameterWithSlashPrefixReadPolicy` entries in the root `template.yaml`, repeated across all three functions (NinefinArticles, Transcript, SECFilings).

Miss the `template.yaml` half and all three Lambdas throw `AccessDeniedException` at cold start. That exact sequence happened once already: one ticket added the param, a later one fixed the missing SAM grant.

See [[ingestion-schemes]] for scheme-side infra and [[sqs-message-attributes]] for consumer-side conventions.
