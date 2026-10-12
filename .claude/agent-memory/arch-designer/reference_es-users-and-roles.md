---
name: es-users-and-roles
description: Adding an Elasticsearch role or bot user in search-infra-connector's top-level terraform root - the file set, the two-bot split, the provision-then-switch ordering trap, and the SSM password fan-out that breaks the SAM Lambdas at cold start.
metadata:
  type: reference
  repo: search-infra-connector
---

The top-level `terraform/` root is deployed per-env by `deploy-{staging,prod}.yml` against
`var.es_endpoint`, so a role lands in **both** ES clusters. Four files: `es_roles.tf` (role, with
`cluster` and `indices` blocks — no role-mappings, users attach roles directly), `es_users.tf`
(user, password from a data source), `secrets.tf` (`data "aws_ssm_parameter"` on
`/elasticsearch/PWD_<NAME>_TF`, created out of band), and `variables.tf` + both `config.tfvars` for
the username. **Naming is hard convention:** role names snake_case `_tf`; usernames kebab `-tf`;
SSM params `_TF`. Validation gate is `make pre-commit` only — trivy is scoped to
`document_ingestion_infra/` and `document_ingestion_scheme/`, not this root.

**Two-bot / two-client split.** `DEFAULT_ELASTICSEARCH_CLIENT` (searchsync-ingestor bot /
`content_ingestor_tf`) backs the V1 typed `ElasticsearchGateway`, used only by legacy
`externals/serverless.py`. `DEFAULT_ELASTICSEARCH_CLIENT_DOCUMENTS` (data-eng-ingestor bot /
`data_eng_ingestor_tf`) backs `ElasticsearchGatewayV2`, the real ECS runtime. Integration-test
fixtures authenticate as `integration_test_tf`, scoped to the `*_test` schemes; the default gateway
matches the production path. Pick per test accordingly, and prefer an idle scheme — index-management
ops act on the whole `{scheme}-*` wildcard.

**Cluster `monitor` is the privilege people miss.** Index-management ops (close/open, put_settings,
put_mapping, simulate_template) issue a `cluster:monitor/state` call for index resolution.
`manage_index_templates` alone is not enough and index-level `manage` does not cover it; a 403 fails
fast at the first unauthorized action, so fixing one privilege just exposes the next. Prefer `monitor`
over cluster `manage` to keep the escalation minimal.

**Rollout ordering trap.** This root is applied by `deploy-*.yml`, but the integration-test job lives
in a *different* pipeline with no cross-workflow ordering. Provisioning a new bot and switching test
code to it in one PR races — provision-then-switch must be two merges.

**Password fan-out: `config.py` eager-loads EVERY bot password.** `DEFAULT_CONFIG = ConfigGateway()`
is built at module import and each `ES_PASSWORD_*_BOT` field's `default_factory` eagerly calls SSM, so
every consumer loads all bot passwords at cold start, including ones it never uses. A new
`/elasticsearch/PWD_*_TF` param therefore needs SSM read access in **two** places: the ECS consumer
(`terraform/document_ingestion_infra/aws_iam.tf`) **and** per-parameter
`SSMParameterWithSlashPrefixReadPolicy` entries in the root SAM `template.yaml`, repeated across all
three Lambdas. Miss the `template.yaml` half and all three throw `AccessDeniedException` at cold
start — this has already happened once, across two tickets.

Caveat: the top-level `terraform/es_*.tf` is flagged legacy/pending-migration and may not fully
reflect the live cluster's grants. See [[ingestion-schemes]], [[sqs-message-attributes]].
