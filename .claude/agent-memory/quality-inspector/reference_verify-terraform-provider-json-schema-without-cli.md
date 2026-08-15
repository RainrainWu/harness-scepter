---
name: verify-terraform-provider-json-schema-without-cli
description: Technique for sanity-checking a hand/AI-authored jsondecode() payload against a third-party Terraform provider's real schema when terraform init/plan can't be run — fetch the provider's own GitHub test fixtures and generated docs via GitHub tools rather than guessing from the HCL resource block alone.
metadata:
  type: reference
---

# Verifying provider-schema-shaped JSON without running terraform

When a diff feeds a `jsondecode(file(...))` blob into a resource's typed attributes (e.g. `signoz_dashboard.spec`) and `terraform init`/`plan` isn't available (no init/no cloud creds, or the constraint against running cloud-mutating commands), pre-commit's `terraform_fmt`/`tflint`/`trivy` hooks do **not** catch schema mismatches — confirmed empirically (DOCS-1135, `search-infra-connector`): none of those three hooks run `terraform validate` against initialized providers, so a `make pre-commit` PASS gives zero schema-correctness signal for a `jsondecode()`-sourced attribute blob.

**Reusable technique that worked well:** most Terraform provider repos (esp. ones generated via `terraform-plugin-docs`, like `SigNoz/terraform-provider-signoz`) publish two directly-checkable sources of truth on GitHub:
1. `docs/resources/<resource>.md` — auto-generated "Nested Schema for `x.y.z`" sections listing every attribute name, Required/Optional, and type, at every nesting depth. `mcp__github__get_file_contents` on this file (it can be large — 100KB+; decode/extract the `text` field, save to scratchpad, then `grep`/`sed` the specific `### Nested Schema for` heading you need rather than reading the whole thing).
2. `tests/testdata/resources/<resource>/**/*.tf.json` — real fixture payloads used in the provider's own acceptance tests, in the exact same shape a caller would write. `mcp__github__search_code` for a distinctive discriminator string (e.g. `composite_query`, `builder_formula`) surfaces these fast; comparing your candidate JSON's nesting/key-names against a fixture is far more reliable than eyeballing the HCL example alone, since fixtures exercise edge cases (nulls, empty collections, less-common variants) the top-level example usage doesn't.

Concretely this resolved a specific ambiguity in DOCS-1135: whether a composite-query sub-query's tagged-union discriminator key was `"kind"` or `"type"` (the *panel-level* `plugin.time_series_panel`/`plugin.composite_query` wrapper uses `"kind"`, but the *inner* `composite_query.spec.queries[].builder_query`/`builder_formula` wrapper uses `"type"` — an inconsistency that looks like a bug until you see it's the real schema, confirmed via `tests/testdata/resources/signoz_dashboard/00/01-cicd.tf.json`).

**How to apply:** for any provider-schema-verification task where you can't run the CLI, budget time for (a) one `get_file_contents` fetch of the resource's `docs/resources/*.md` (expect to need the "output too large, saved to file" fallback — extract/save to scratchpad, then grep specific headings), and (b) one `search_code` query for a distinctive nested key from the payload under review, followed by fetching the matching `tests/testdata/.../*.tf.json` fixture. This is far higher-confidence than "the JSON looks plausible" and catches exactly the kind of structural-reshape risk a schema-transform script is prone to.
