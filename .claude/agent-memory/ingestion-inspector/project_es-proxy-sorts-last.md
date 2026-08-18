---
name: es-proxy-sorts-last
description: scan-es-indexes.sh's "last" partition field is wrong when an undated proxy index exists — its name sorts after dated partitions alphabetically
metadata:
  type: project
---

`scan-es-indexes.sh` section "3. Partition summary" computes `last` as the alphabetically-last
index name from `_cat/indices` sorted by `index`. For `type_agnostic-primary` (and likely other
`type_agnostic-*` indexes), the undated proxy/base index is named `<idx>-proxy`, and `'p'` (0x70)
sorts after digit characters like `'2'` (0x32) in `YYYY.MM.01` suffixes. So the script's `last`
field reports the proxy index, not the most recent dated partition.

**Why:** discovered on a staging `type_agnostic-primary` check-index run (2026-08-18): script said
`last = type_agnostic-primary-proxy`, but the real last dated partition (confirmed via a follow-up
`_cat/indices` call filtered to `docs.count > 0`) was `type_agnostic-primary-2026.08.01`, matching
the current month.

**How to apply:** when building the `es-layout` partitioning block, never take the script's `last`
line at face value — cross-check it against the `proxy_index` line (same section) and against the
last non-`unknown` year in the "4. Volume by year" section. If they disagree, the dated partition
wins; report the proxy separately as `proxy_index`, never as `last`. This likely holds for any
`type_agnostic-*` index sharing this proxy-index naming convention, not just `-primary`. Related:
[[es-layout-json-shape]].
