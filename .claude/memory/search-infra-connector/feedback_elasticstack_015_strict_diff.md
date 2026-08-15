---
name: feedback-elasticstack-015-strict-diff
description: elasticstack 0.15.x plugin-framework resources reject post-apply state drift; explicitly include ES default fields in template JSON to match what ES returns
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 7faaf235-ac71-460e-9e2a-7f82ba6c1abf
---

After the elasticstack provider's 0.15.0 migration of `elasticstack_elasticsearch_component_template` (and `elasticsearch_index_template`) to the plugin framework, the provider now strictly validates that the state ES returns after apply matches what Terraform sent. Any field ES auto-populates that wasn't in the request triggers a `"produced an unexpected new value"` error.

**Symptom seen with this repo:** custom analyzer block omitted `"type": "custom"`. ES auto-injects it (because supplying a tokenizer + filter implies a custom analyzer), and the post-apply diff check fails on `.template.settings`.

**Why:** plugin-framework resources don't have the same "round-trip and normalize" behavior the old SDK had. Drift between sent and returned state is now an error rather than a silently-tolerated re-apply.

**How to apply:** When writing index/component template JSON for elasticstack 0.15+, explicitly include any ES default fields that would otherwise be auto-injected on apply:
- Custom analyzers: include `"type": "custom"` even when implied
- Token filters: include `"type"` explicitly
- Anything else where ES has a default value: write it out

Diagnose by reading the error message — it shows `was cty.StringVal(...)` (what TF sent) and `now cty.StringVal(...)` (what ES returned). The diff between them is exactly what to add to the JSON. JSON-encoding differences like `&` → `&` are normalization and harmless.

Related: [[feedback-terraform-version-pinning]] — the user wanted to stay on 0.14.x precisely to avoid this kind of churn before deciding to upgrade.

**Second failure mode (plan-time, not apply-time):** upgrading against pre-existing 0.14.x state also fails plan with `Failed to parse prior index settings as JSON` on every component template that doesn't declare `settings` — see [[feedback_elasticstack_016_settings_json_parse]] for the cause and the `state rm` fix. The pragmatic unblock, if you don't want the migration now, is to revert the pin to 0.14.5 in `terraform/versions.tf` and scope it as its own task.
