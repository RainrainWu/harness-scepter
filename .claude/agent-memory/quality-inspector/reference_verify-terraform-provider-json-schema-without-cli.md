---
name: verify-terraform-provider-json-schema-without-cli
description: How to sanity-check a jsondecode() payload against a third-party Terraform provider's real schema when terraform init/plan can't be run — fetch the provider's own generated docs and test fixtures.
metadata:
  type: reference
---

`terraform_fmt`/`tflint`/`trivy` do **not** run `terraform validate` against initialized providers, so a clean `make pre-commit` gives zero schema-correctness signal for a `jsondecode(file(...))`-sourced attribute blob.

Most provider repos (anything generated with `terraform-plugin-docs`) publish two directly checkable sources of truth on GitHub:

1. **`docs/resources/<resource>.md`** — auto-generated "Nested Schema for `x.y.z`" sections listing every attribute, Required/Optional, and type at each depth. Fetch with `mcp__github__get_file_contents`; expect 100KB+, so save to scratchpad and grep the specific heading rather than reading it whole.
2. **`tests/testdata/resources/<resource>/**/*.tf.json`** — real fixtures from the provider's own acceptance tests, in exactly the shape a caller writes. `mcp__github__search_code` for a distinctive discriminator key finds them fast, and they exercise nulls, empty collections and rarer variants that the docs' example usage doesn't.

This resolved a real ambiguity on `signoz_dashboard`: whether a tagged-union discriminator was `"kind"` or `"type"`. The panel-level wrapper uses `"kind"` while the inner `composite_query.spec.queries[]` wrapper uses `"type"` — an inconsistency that looks like a bug until a fixture shows it's the schema.

**How to apply:** budget one `get_file_contents` on the resource docs plus one `search_code` for a distinctive nested key followed by fetching the matching fixture. Far higher confidence than "the JSON looks plausible", and it catches exactly the structural-reshape risk a schema-transform script is prone to.
