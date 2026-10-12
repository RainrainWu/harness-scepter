---
name: sic-pyrefly-pydantic-alias-init
description: In search-infra-connector, pyrefly rejects constructing a pydantic model by field name when the field has an alias, even with populate_by_name=True — use model_validate with the alias key
metadata:
  type: reference
  repo: search-infra-connector
---

`DocumentMetadataCommon` declares `timestamp: AwareDatetime = Field(alias="@timestamp")` under
`model_config = ConfigDict(populate_by_name=True)`. Runtime accepts `Model(timestamp=...)`, but pyrefly's
pydantic plugin builds `__init__` from the **alias only** and fails with
`Missing argument \`@timestamp\` in function ...__init__ [missing-argument]`.

Write `Model.model_validate({"@timestamp": ..., ...})` instead — that is also what the existing tests in
`tests/domain/test_type_agnostic_doc.py` do, so no suppression is needed. Do not reach for
`# pyrefly: ignore`.

Same trap applies to any aliased field in that repo (`uuid`/`date` aliases in `src/domain/data_source.py`).

See [[sic-precommit-needs-uv-sync]] for getting the hooks to run at all in a fresh worktree.
