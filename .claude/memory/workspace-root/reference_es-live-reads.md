---
name: es-live-reads
description: "How to read live Elasticsearch templates/ILM/indices per env — use the .es.vpce data endpoint with curl and the SSM-stored MCP API key; the Agent Builder MCP tools and the Kibana console proxy both cannot do it, and Kibana saved objects are RBAC-blocked with this key."
metadata:
  node_type: memory
  type: reference
  originSessionId: b33d0f8a-bedc-4c31-bf78-b94a4853c1fd
  modified: 2026-08-14T21:07:58.885Z
---

Reading the **live deployed** ES definition (index templates, component templates, ILM policies, indices) for staging/prod. Backs the ES index mode of the check-corpus skill (renamed from check-index 2026-08-15, when the S3 check-artifacts skill was merged into it).

**Endpoints** (VPCE — need 9fin VPN): staging `https://staging2.es.vpce.eu-west-1.aws.elastic-cloud.com:443`, prod `https://ninefin-prod.es.vpce.eu-west-1.aws.elastic-cloud.com:443`. Note these are the `.es.` hosts — the MCP config stores the `.kb.` (Kibana) hosts, so swap `.kb.`→`.es.` and drop the `/api/agent_builder/mcp` path.

**API key:** reuse the Agent Builder MCP key, fetched from SSM (see [[es-mcp-keys-from-ssm]]) — it is no longer plaintext in `~/.claude.json`. Despite holding only minimal Agent Builder privileges it reads `_index_template/*`, `_component_template/*`, `_ilm/policy/*` and `_cat/indices/*` fine (all 200). No admin key needed for read-only checks.

**What does NOT work — go straight to the ES data endpoint with curl:**
- The Agent Builder MCP tools (`platform_core_*`) can't read templates or ILM at all.
- The Kibana console proxy (`/api/console/proxy`) **404s**.
- **Kibana saved objects (dashboards/lens/visualizations) are unreadable with this key** (checked prod 2026-08-11), via two independent blocks: the ES route is refused (`.kibana/_search` → `403 security_exception … restricted indices`, and the real `.kibana_analytics_*` indices don't appear even with `expand_wildcards=all`); and the saved-objects API (`<kb-host>/api/saved_objects/_find`, header `kbn-xsrf: true`) authenticates and returns **HTTP 200** but silently RBAC-filters to nothing — `type=config` yields 12 objects while `dashboard`/`lens`/`visualization`/`search`/`index-pattern` all yield 0. **A zero count there means "no feature privilege", not "no such object."** Only one space exists (`default`), so a missing space isn't the cause. Reading a dashboard needs a key whose role grants the Dashboard/Analytics *feature* read privilege, or a UI export (Stack Management → Saved Objects → Export) as NDJSON.

Terraform source of truth: `search-infra-connector/terraform/` — `document_ingestion_scheme/` module for `type_agnostic-*`, `modules/elasticsearch_ingestion/` for `public_pdfs-body_search`.
