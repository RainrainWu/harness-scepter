# Breeze retro log

Each accepted change from a retro and its expected effect, without company details.

## 2026-12-02: stop a run early when its source tools are missing
- Expected effect: a run whose Slack, Notion or Linear tools are not loaded reports the gap in one
  line after one check, instead of several failed searches.
- How to verify: after a week, the scan runs' final messages show one check and one gap line, with
  no repeated tool searches.
