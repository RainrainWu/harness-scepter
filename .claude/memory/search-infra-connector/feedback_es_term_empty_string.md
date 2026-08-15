---
name: feedback-es-term-empty-string
description: "ES `term` queries reject empty-string values with `query_shard_exception: empty String`; mustache templates with optional UUID-like params must use a sentinel fallback"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 7faaf235-ac71-460e-9e2a-7f82ba6c1abf
---

ES rejects `{"term": {"field": ""}}` at query-build time with `query_shard_exception: failed to create query: empty String` **when the field is numeric** (e.g. `company_id` integer). The whole search fails — even if only one branch among many has the empty value.

Behavior by field type (verified on this cluster):
- **Integer / numeric `term` with empty string** → fails the whole search.
- **Keyword `term` (e.g. UUID) with empty string** → silently matches no documents; no error. So passing `""` to skip a keyword-term branch is fine.

This bites mustache search templates whose params end up unrendered (caller didn't pass the param, mustache substitutes empty). Most common offender: an `int`-typed param like `company_id` rendered as `"{{company_id}}"` inside a `term` filter.

**How to apply:** Decide per-param whether it's required or optional, and treat them differently:
- **Required params**: do NOT add a fallback. Let ES throw the empty-string error — that's the loudest signal to the caller they violated the contract.
- **Optional params on keyword fields**: fallback to a sentinel value that's syntactically valid but matches no real document. The zero UUID `00000000-0000-0000-0000-000000000000` is the canonical choice for UUID-keyword fields.

Example fallback for an optional UUID param:

```
"{{document_uuid_x}}{{^document_uuid_x}}00000000-0000-0000-0000-000000000000{{/document_uuid_x}}"
```

The zero UUID `00000000-0000-0000-0000-000000000000` is the canonical "no document" sentinel for UUID-keyword fields. For other keyword fields, pick a similarly impossible-real value.

Doesn't apply to:
- `terms` queries — those accept empty arrays without error (the array form is fine, just `term`'s single-value form is brittle).
- Integer fields — `term: {"company_id": 0}` is a valid no-op, doesn't throw.
- Numeric/boolean params on `match`/`range` etc. — those are not the failure mode.

Related: [[feedback-elasticstack-015-strict-diff]] is unrelated (that's about state drift between request and response), but both surface as cryptic-looking provider/ES errors that point at template-construction patterns.
