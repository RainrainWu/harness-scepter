---
name: es-alias-existence-probe
description: _cat/aliases returns HTTP 200 with an empty array for a non-existent alias, so it cannot be used as an alias-existence check; use _resolve/index instead
metadata:
  type: reference
  repo: search-infra-connector
---

`GET _cat/aliases/<name>` treats `<name>` as a **pattern**, so a name that matches nothing returns
**HTTP 200 with body `[]`** — not a 404. Any check written as "404 means the alias is absent" against
that endpoint silently passes for names that do not exist.

Use `GET _resolve/index/<name>` instead: it returns `404 index_not_found_exception` for a bare
non-alias name, and for a real alias returns `{"indices":[],"aliases":[{"name":…,"indices":[…]}]}`,
which also hands you the backing-index list in the same call.

Verified 2026-09-01 against production: `type_agnostic-primary` (the index-name *prefix*) gives
200+`[]` from `_cat/aliases`, but 404 from both `_resolve/index` and `_count`. The real alias is
`type_agnostic-primary-alias`.

**Why:** `inspect-doc`'s `references/elasticsearch.md` warns that the bare name "404s as an alias",
which is true for search/`_resolve` but not for the `_cat` endpoint — probing the wrong endpoint
inverts the reachability finding.

**How to apply:** In any alias-reachability step, resolve with `_resolve/index` and treat `_cat/aliases`
output as informational listing only.
