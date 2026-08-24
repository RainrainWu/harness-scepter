---
name: pyrefly-pydantic-parity
description: How pyrefly's native pydantic support maps to the pydantic.mypy plugin's strictness knobs — the gaps that matter for a mypy→pyrefly migration. Checked at the pinned 1.1.1.
metadata:
  type: reference
  repo: search-infra-connector
---

Pyrefly has native pydantic v2 support but does not map 1:1 to the `pydantic.mypy` plugin. The core difference: the mypy plugin applies strictness *globally via config*; pyrefly reads config *off each model* and defaults to lax.

- **`init_forbid_extra`**: the mypy plugin forbids extra kwargs statically on every model regardless of runtime config. Pyrefly only forbids them on models declaring `extra="forbid"` (or `strict=True`), and there is **no** global error code for "forbid extras everywhere". Reaching parity means per-model `model_config`, which is **not** a safe bulk edit — `extra="forbid"` changes runtime behaviour, so models using `extra="ignore"` for env or loose-payload parsing (pydantic-settings classes) must be left alone. mypy's forbid was static-only.
- **`init_typed`**: pyrefly synthesises a typed `__init__` rather than `Any`, but in lax mode widens fields to coercion unions (`LaxInt = int|bool|float|str|bytes|Decimal`). Exact strict-type parity needs `strict=True` on the model.
- **`warn_required_dynamic_aliases`**: no equivalent at 1.1.1 — pyrefly's docs say it doesn't recognise `alias_generator`, and there's no config knob. Upstream issue closed and its PR abandoned, so a fix may land later; re-check on any version bump.
- **Suppression**: `# pyrefly: ignore[error-code]`, and `# type: ignore` is honoured. `# pyright: ignore` only via `permissive-ignores`.
- **Config**: `[tool.pyrefly.errors]` is per-code `error|warn|ignore`; `preset`, `check-unannotated-defs` and `strict-callable-subtyping` exist. None substitutes for `init_forbid_extra`.

Practical consequence for review: any model relying on the old static typo protection, without `extra="forbid"` on itself, has silently lost it. Verify empirically with a synthetic `Model(x=1, bogus=2)` under `uv run --active pyrefly check` rather than assuming parity.
