# Umbrella retro log

Each accepted change from a retro and its expected effect, without company details.

## 2026-12-02: Look around lists dependency update pull requests with no review
- Expected effect: a dependency update pull request the daily check misses shows up as a
  suggestion within one working day instead of never.
- How to verify: after a week, every dependency update pull request opened in a listed
  repository has a /pr-review worker or a Look around suggestion within one working day.
