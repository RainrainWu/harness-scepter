---
name: feedback_es_api_key_requires_basic_auth
description: Creating a privileged ES API key via Terraform fails under API-key auth; must use basic (user/password) auth
metadata: 
  node_type: memory
  type: feedback
  originSessionId: f5ef02ea-4c4e-4e24-975e-6313f672147b
---

`elasticstack_elasticsearch_security_api_key` fails with `400 illegal_argument_exception: creating derived api keys requires an explicit role descriptor that is empty (has no privileges)` when the elasticstack provider authenticates with an **API key** (which the default provider in `document_ingestion_infra/__providers.tf` does — `api_key = ...ELASTICSEARCH_API_KEY`).

**Why:** Elasticsearch forbids an API-key-authenticated client from minting a *privileged* (derived) API key — a child key created under API-key auth must have an empty role descriptor. This is a hard rule regardless of how powerful the parent key is; even a superuser API key can't do it.

**How to apply:** Create API-key resources under a **basic-auth** (username/password) elasticstack provider. In `document_ingestion_infra` an aliased `provider "elasticstack" { alias = "basic_auth" ... username/password }` uses `var.es_username_data_eng_ingestor_bot` + SSM `/elasticsearch/PWD_DATA_ENG_INGESTOR_BOT_TF`; set `provider = elasticstack.basic_auth` on the resource. Caveat: the basic-auth user must hold `manage_api_key`/`manage_security` AND already possess every privilege being granted (keys are capped at the creator's privilege subset) — Kibana application privileges are the likely gap for an ingestion bot. Related: [[feedback-es-term-empty-string]].
