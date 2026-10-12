---
name: es-proxy-sorts-last
description: scan-es-indexes.sh's "last" partition field reports the undated proxy index, not the newest dated partition — 'p' sorts after digits.
metadata:
  type: reference
  repo: search-infra-connector
---

`scan-es-indexes.sh`'s partition summary computes `last` as `$ix[-1].index` — the alphabetically last index from `_cat/indices` sorted by name. The undated base index is `<idx>-proxy`, and `'p'` (0x70) sorts after the digits in a `YYYY.MM.01` suffix, so `last` reports the proxy rather than the most recent dated partition. Re-verified 2026-09-25: `scan-es-indexes.sh:177` still emits `$ix[-1].index`.

Observed on a staging `type_agnostic-primary` run: the script said `last = type_agnostic-primary-proxy` while the real newest dated partition was `type_agnostic-primary-2026.08.01`.

**How to apply:** never take the script's `last` line at face value. Cross-check it against the `proxy` line in the same section and against the last non-`unknown` year in the volume-by-year section. If they disagree, the dated partition wins — report the proxy separately, never as `last`. Applies to any `type_agnostic-*` index sharing this proxy-naming convention.
