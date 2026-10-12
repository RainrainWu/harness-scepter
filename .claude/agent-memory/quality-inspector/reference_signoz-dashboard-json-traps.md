---
name: signoz-dashboard-json-traps
description: Two silent traps in search-infra-connector's SigNoz dashboard JSON — composite legend keys in custom_colors need the closing brace before any suffix, and the SQS panels order series by builder_query array position rather than query name. No tool catches either.
metadata:
  type: reference
  repo: search-infra-connector
---

Nothing validates `terraform/signoz/static/dashboard__es_ingestion_infra.json`'s semantics —
`terraform validate`, `make pre-commit` and `terraform plan` all stay green on both traps, because
the JSON is syntactically valid and the provider schema doesn't check legend-key strings against
query output.

## `custom_colors` composite-key brace placement

SigNoz renders a `group_by` result as `{attr="value"}`, and any suffix comes **after** the closing
brace: `{scheme="primary"} (failed)`, `{scheme="primary"}_indexed`. Moving the brace after the
suffix (`{scheme="primary" (failed)}`) produces a key SigNoz never matches, so the colour override
silently falls back to auto-assigned.

**Check:** whenever a diff touches `custom_colors`/`customColors`, grep for a suffix *inside*
braces (`\(failed\)}` and similar). If the malformed form also exists in the mirrored
`signoz.json`, say so — otherwise the next fold-in reintroduces it. Non-blocking (colour only),
but worth surfacing every time.

## SQS panels order series by array position

Three panels (`sqs-available-messages`, messages-deleted, not-visible) each carry one
`builder_query` per queue rather than a single `group_by` query, because a group-by can only sort
by name or value and reading order wouldn't match drain priority. So series order follows **array
declaration position**, not the query letter — a new highest-priority tier is front-inserted as
the first element even if its letter sorts last. This is the file's stated design intent, never
confirmed against a live SigNoz instance; if a future round can check the rendered dashboard, do
so once and update this note.

**When reviewing a tier add/remove:** confirm the new block's aggregation fields match *its own*
panel's other queries (panels legitimately differ from each other); confirm the query letter
doesn't collide with the unrelated A–F panel in the same file; confirm the `custom_colors` key is
character-identical to the new `legend` string; and check the panels' `description` prose, which
hardcodes the queue count and letter range and goes stale on every addition.
