---
name: feedback-es-search-template-naming
description: "ES stored search template script_ids must be snake_case with single underscores between words; `__v1` style separators are rejected"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 7faaf235-ac71-460e-9e2a-7f82ba6c1abf
---

When naming ES stored scripts / search templates (the `script_id` field on `elasticstack_elasticsearch_script`), use snake_case with **only a single underscore between words**. Double-underscore separators like `name__v1` or `name__subtype__v1` are rejected by ES validation.

**Why:** the user enforces this as a project convention. They explicitly flagged it after multiple files had been created with `__v1` and `__transcripts__` style separators, requiring a fan-out rename across filenames, `script_id`s, and resource names.

**How to apply:**
- When suggesting a new search template name, use one underscore between every word (`get_relevant_chunks_by_document_uuid_transcripts_v1`).
- Mirror the same name across: the JSON filename, the Terraform resource label, and the `script_id` attribute — all three should be identical to avoid drift like the rename round-trip we hit.
- Treat the version suffix `_v1` as just another word, not a special separator.
