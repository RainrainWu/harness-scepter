# Breeze retro log

Each accepted change from a retro and its expected effect, without company details.

## 2026-12-02: stop a run early when its source tools are missing
- Expected effect: a run whose Slack, Notion or Linear tools are not loaded reports the gap in one
  line after one check, instead of several failed searches.
- How to verify: after a week, the scan runs' final messages show one check and one gap line, with
  no repeated tool searches.

## 2026-12-09: refresh a missing or stale priority brief before any scheduled run
- Expected effect: the priority brief always exists and is at most 8 days old, even when the weekly
  run is missed, so event briefs have a baseline and Umbrella has a current planning input.
- How to verify: after a week, the saved priority brief's refresh date is never more than 8 days
  old, and no event brief says it compares against no baseline.
