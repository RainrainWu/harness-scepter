---
name: pydantic-mixin-validator-name-collision
description: Two mixins of one pydantic model defining same-named @field_validator silently keeps only the first in MRO, and the mixin-level test stays green — assert through the composed model
metadata:
  type: reference
  repo: search-infra-connector
---

`__pydantic_decorators__.field_validators` is keyed by the **function's name in the class
namespace**, not by the field it validates. Two mixins of the same model defining validators with
one name means only the first in MRO survives; the other field silently loses its coercion, with
no warning from pydantic (2.13). Inspect with `Model.__pydantic_decorators__.field_validators`.

In `src/domain/type_agnostic_doc.py`, `DocumentMetadataCommon` and `DocumentMetadataPermission`
are both bases of `TypeAgnosticDocument`, `TypeAgnosticDocumentFlat` and their tenant subclasses,
so a generic name like `translate_empty_list` on both is a live hazard; distinct per-field names
are the fix.

**Base order decides which test detects it, and the intuitive answer is wrong.**
`DocumentMetadataCommon` comes first, so under a shared name the surviving entry binds to its
field — that field's composed test stays green and only the *losing* field's test fires. A test
constructing the mixin directly sees no collision at all, so CI stays green.

**How to apply:** when a reviewer asks to make a validator name "more general", check the other
mixins of every composed model first, and assert through the composed model rather than the mixin.

Related: [[sic-pyrefly-pydantic-alias-init]]
