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

## 2026-12-09: Workers load the skill they are routed to
- Expected effect: every worker started for a routed skill runs that skill, or stops and says it
  could not load it; none works silently by other rules.
- How to verify: after a week, every worker report in the bot's work history shows its skill
  loaded or a stop report, and none says it used other rules instead.

## 2026-12-09: Scheduled runs cover the time since the last finished run
- Expected effect: after a failed or missed run, the next run covers the whole gap by rule, so no
  event in a watched source is skipped.
- How to verify: after a week, each run that follows a failed or missed one states a window that
  starts where the last finished run ended, and nothing from the gap lacks a worker or a reply.

## 2026-12-09: Items close only once their follow-ups are settled
- Expected effect: no offer or follow-up is left in a closing comment; each is done, asked on its
  own item, or dropped with a reason.
- How to verify: after a week, no item closed in the week has an unanswered offer in its comments.

## 2026-12-10: Worker specs ask for the agents their skill names
- Expected effect: every worker started for a routed skill runs the agents the skill names; none
  skips them because its task did not ask for helpers.
- How to verify: after a week, every routed worker's report or transcript shows the skill's agents
  ran, and none says it skipped a step because the task allowed no helpers.

## 2026-12-10: SOUL sync runs hourly behind a precheck
- Expected effect: a merged change to the bot's SOUL or the shared rules reaches the local SOUL
  within about an hour of the machine being up, with no skipped days and no reruns by hand.
- How to verify: after a week, the sync's run history shows no failed or skipped run without a
  completed run within two hours, and no manual run.

## 2026-12-10: Approved dependency updates that fall behind are updated, then merged
- Expected effect: approved dependency update pull requests merge one CI run after falling
  behind their base, with no wait for the update bot and no extra question to the owner.
- How to verify: after a week, no approved dependency update pull request waits longer than one
  CI run between merges, and no item asks the owner about updating a branch.

## 2026-12-10: Peer reviews keep description, rollout and scope findings for the owner
- Expected effect: posted peer review comments are about the change itself, and the owner keeps
  most drafted comments when submitting a pending review.
- How to verify: after a week, no posted peer comment is about the description, rollout timing or
  ticket scope, and submitted pending reviews keep most of their drafted comments.
