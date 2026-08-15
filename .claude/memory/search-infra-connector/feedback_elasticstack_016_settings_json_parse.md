---
name: feedback_elasticstack_016_settings_json_parse
description: "elasticstack 0.16 upgrade fails plan with \"Failed to parse prior index settings as JSON\" on component templates"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: f5ef02ea-4c4e-4e24-975e-6313f672147b
---

Upgrading the `elastic/elasticstack` provider to **0.16.0** (from SDKv2-era 0.14.5) breaks `terraform plan` on `elasticstack_elasticsearch_component_template` resources with:
- `Invalid index settings JSON ... Failed to parse prior index settings as JSON during semantic comparison: unexpected end of JSON input`
- `Semantic Equality Check Error: unexpected end of JSON input`

**Why:** 0.16.0 migrated component_template (and index/index_template) to the plugin framework with a semantic-equality comparator that runs `json.Unmarshal` on the *prior state* value. The old SDKv2 provider stored omitted `settings`/`mappings` as empty string `""` in state; `json.Unmarshal("")` fails. The 0.16 normalization fix (PR #3175 / issue #609) only fixes reads from ES, not the empty strings already in statefile.

**How to apply:** For component templates (idempotent PUT upsert, config matches live), the clean fix is `terraform state rm elasticstack_elasticsearch_component_template.<r>` for each, then `plan`/`apply` — it rewrites clean 0.16 state with no ES change. Import alternative needs `<cluster_uuid>/<name>` (note `synonyms_distress__v1` has double underscore). For `elasticsearch_index` resources expect the same error class but DO NOT `state rm` (index PUT on existing index errors) — re-import instead. Related: [[feedback-elasticstack-015-strict-diff]], [[feedback-terraform-version-pinning]].
