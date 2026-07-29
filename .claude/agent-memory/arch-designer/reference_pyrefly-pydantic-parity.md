---
name: pyrefly-pydantic-parity
description: How pyrefly's native pydantic support maps to the pydantic.mypy plugin's strictness knobs (init_forbid_extra / init_typed / warn_required_dynamic_aliases) — key gaps for any mypy→pyrefly migration
metadata:
  type: reference
  repo: search-infra-connector
---

Pyrefly (checked at v1.1.1) has native pydantic v2 support but does NOT map 1:1 to the `pydantic.mypy` plugin. The core architectural difference: the mypy plugin applies strictness *globally via config*; pyrefly reads config *off each model* and defaults to lax.

**init_forbid_extra:** mypy plugin forbids extra kwargs statically on EVERY model regardless of runtime config. Pyrefly only forbids extras on models that declare `extra="forbid"` (or `strict=True`); default lax mode allows extras. There is NO global pyrefly error code for "forbid extras everywhere". Reaching parity means adding `model_config = ConfigDict(extra="forbid")` per model — but that is NOT a safe bulk edit: `extra="forbid"` changes runtime behaviour too, so models using `extra="ignore"` for env/loose-payload parsing (e.g. pydantic-settings config classes) must be left alone. mypy's forbid was static-only.

**init_typed:** pyrefly natively synthesises a typed `__init__` (not `Any`), but in lax mode widens field types to coercion unions (e.g. `LaxInt = int|bool|float|str|bytes|Decimal`). Exact strict-type parity needs `strict=True` on the model; otherwise it's "typed but coercion-tolerant".

**warn_required_dynamic_aliases:** NO equivalent in 1.1.1. Pyrefly docs say it "does not yet recognize alias_generator". No config knob. (facebook/pyrefly#2942 closed 2026-07-24, PR #2946 abandoned — a fix may land post-1.1.1.)

**Suppression:** pyrefly uses `# pyrefly: ignore[error-code]` and also honours `# type: ignore`. `# pyright: ignore` only via `permissive-ignores`.

**Config:** `[tool.pyrefly.errors]` = per-code `error|warn|ignore`; `preset = "strict"`, `check-unannotated-defs`, `strict-callable-subtyping`. None substitutes for `init_forbid_extra`.

See [[ingestion-schemes]] for the domain models affected in search-infra-connector.
