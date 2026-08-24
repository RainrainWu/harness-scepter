---
name: es-integration-bot-privileges
description: Which ES bot each search-infra-connector gateway authenticates as, and what integration_test_tf can now do — index manage plus cluster manage_index_templates and monitor, all landed on main.
metadata:
  type: reference
  repo: search-infra-connector
---

Integration tests touching Elasticsearch index *management* (close/open, put_settings, put_mapping, simulate_template) must account for which bot the gateway authenticates as.

- **`es_cli_int_test` / `document_indexer_int_test` fixtures** authenticate as the integration_test bot (`integration_test_tf`, `terraform/es_roles.tf`), scoped to `type_agnostic-{primary_test,primary_private_test,primary_tenant_test}-*`.
- **Default `ElasticsearchGatewayV2()`** authenticates as the searchsync ingestor bot (`content_ingestor_tf`) — the gateway the CLI ops actually run under in the `document-ingestion-infra-deploy-*` workflows.

**Current grants on main** (verified 2026-08-24): `integration_test_tf` has index privileges `read, view_index_metadata, write, index, create, create_doc, delete, delete_index, maintenance, manage` and cluster `["manage_index_templates", "monitor"]`. That is sufficient for the full `reapply_index_schema` / `reopen_indexes` path including the raw-client test helpers.

The non-obvious part, learned the hard way: `manage_index_templates` alone is **not** enough. Those ops issue a `cluster:monitor/state` call for index resolution, which needs cluster `monitor` — index-level `manage` does not cover it, and a 403 fails fast at the first unauthorized action, so fixing one privilege just exposes the next. Prefer `monitor` over `manage` at cluster level to keep the escalation minimal.

Caveat: the top-level `terraform/es_*.tf` is flagged legacy/pending-migration and may not fully reflect the live cluster's grants.

**How to apply:** for integration tests of scheme-wide index-management ops, use either the integration_test role or the default service gateway (which matches the production path). These ops act on the whole `{scheme}-*` wildcard, so pick an idle scheme to limit blast radius — and note [[xdist-group-markers-are-inert]] means marker-based grouping isn't preventing collisions today.
