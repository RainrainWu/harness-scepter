---
name: feedback-terraform-version-pinning
description: "Use `~> X.Y.Z` (three-part) to lock to patch-only updates on a single minor version; `~> X.Y` (two-part) silently allows new minor versions"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 7faaf235-ac71-460e-9e2a-7f82ba6c1abf
---

When the user says "stay on X.Y.x" or "avoid X.(Y+1).x" for a Terraform provider, use the three-part pessimistic constraint `~> X.Y.0`, not `~> X.Y`.

Terraform's `~>` (pessimistic constraint) operator semantics depend on the number of version parts:
- `~> 0.14` → `>= 0.14, < 1.0` — allows 0.15, 0.16, etc.
- `~> 0.14.0` → `>= 0.14.0, < 0.15.0` — allows only 0.14.x

**Why:** The user explicitly wanted to avoid the elasticstack provider's 0.15.x release (no synonyms-related changes they wanted, and presumably other concerns) but their existing `~> 0.14` would have let it in on the next `terraform init -upgrade`.

**How to apply:** Whenever updating `required_providers` version constraints, default to the three-part form for the lower bound. Audit sibling `versions.tf` / `__versions.tf` files in modules — root configs often pin exactly (e.g. `"0.14.5"`) while module configs use looser ranges that can drift.
