# Umbrella retro log

Each accepted change from a retro and its expected effect, without company details.

## 2026-12-02: Look around lists dependency update pull requests with no review
- Expected effect: a dependency update pull request the daily check misses shows up as a
  suggestion within one working day instead of never.
- How to verify: after a week, every dependency update pull request opened in a listed
  repository has a /pr-review worker or a Look around suggestion within one working day.

## 2026-12-02: One approve-and-merge question per safe dependency update pull request
- Expected effect: one owner question per safe dependency update pull request instead of
  separate rebase, approve and merge rounds.
- How to verify: after a week, items for dependency update pull requests show one owner
  question each, and none asks about a pull request that was already merged.

## 2026-12-02: SOUL sync compares automations with changed rows
- Expected effect: an automation or Look around setting that no longer matches a changed SOUL
  row reaches the owner within a day of the change.
- How to verify: after a week, each SOUL change has a SOUL sync item or note covering the
  automations it affects, and no mismatch turns up later by chance.
