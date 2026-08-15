---
name: es-integration-bot-privileges
description: Which ES bot each search-infra-connector gateway authenticates as, and what the integration_test role can do — index-management privileges (manage + cluster manage_index_templates) are being added on DOCS-1140/PR #327, not yet on main.
metadata:
  type: reference
  repo: search-infra-connector
---

Integration tests touching Elasticsearch index *management* (close/open, put_settings, put_mapping, simulate_template) must account for which bot the gateway authenticates as.

- **`es_cli_int_test` / `document_indexer_int_test` fixtures** authenticate as the **integration_test bot** (`integration_test_tf` role, top-level `terraform/es_roles.tf`), scoped to `type_agnostic-{primary_test,primary_private_test,primary_tenant_test}-*`.
- **Default `ElasticsearchGatewayV2()`** authenticates as the **searchsync ingestor bot** (`content_ingestor_tf`) — the gateway the CLI ops actually run under in the `document-ingestion-infra-deploy-*` workflows, so in the live cluster it has the manage privileges those commands need.

**Privilege status (verify before relying on either state):** on `main` the `integration_test_tf` role grants read/write/index/create/create_doc/delete/delete_index/maintenance but **no `manage` and no cluster privileges**, so it cannot run `reapply-es-index-schema` / `reopen-es-indexes`. **DOCS-1140 (PR #327, draft as of 2026-08-14) adds `"manage"` to the index privileges plus `cluster = ["manage_index_templates"]`** — once that merges and applies, the integration_test bot can run these ops directly. Check `git log origin/main -- terraform/es_roles.tf` rather than assuming which state is live.

Caveat: the top-level `terraform/es_*.tf` is flagged legacy/pending-migration and may not fully reflect the live cluster's grants.

**How to apply:** for integration tests of scheme-wide index-management ops, either use the extended integration_test role (post-DOCS-1140) or the default/service gateway (matches the production path). These ops act on the whole `{scheme}-*` wildcard pattern, so pick an idle scheme to limit blast radius — and note that [[xdist-group-markers-are-inert]] means marker-based grouping is not actually preventing collisions today.
