---
name: retro
description: Lets a bot review its own recent work, find recurring problems, and return at most three evidence-backed improvement proposals for claude-workspace, with their retro-log entries and feedback for the owner, as a package the caller turns into a pull request.
disable-model-invocation: true
argument-hint: "[weekly | joint] [window]"
---

# retro

## Boundaries
- Never propose: loosening escalation conditions, loosening reviews, expanding tool permissions,
  changing this skill, or changing another bot's SOUL beyond what joint mode allows. Turn such
  findings into feedback for the owner.
- Never write rules into memory. If memory holds wrong facts, list the exact lines for the owner to
  remove.
- Never edit claude-workspace or open pull requests. Return the proposal package to the caller.
- Every proposal needs evidence from at least two incidents. At most three proposals and three
  feedback items per run.
- Do not delegate; this is the bot's own review.

## Inputs
Provided by the caller:
- The bot's name.
- The mode. Default: weekly.
- The window. Default: the last seven days.
- The path to claude-workspace.

## Process
1. Collect the evidence listed in references/signals-and-evidence.md, including the owner's notes
   marked "retro:" and last week's accepted proposals from the bot's retro-log.md.
2. Classify each event as went well, friction, or failure, and keep only the patterns that occurred
   at least twice.
3. Attribute each pattern to a layer with references/layer-attribution.md.
4. Check whether last week's accepted changes had their expected effect; propose a revert for any
   that did not.
5. Write the proposals with assets/proposal-template.md, following references/proposal-rules.md,
   each with a retro-log entry from assets/retro-log-entry-template.md.
6. Write the report with assets/retro-report-template.md.

## Modes
- weekly: one bot reviews its own work.
- joint: run in the group room with all bots, and review hand-offs, deadlocks, escalations and
  misrouted events. Proposals may also target the shared collaboration rules
  (bots/_shared/collaboration.md) and the Peer sections of the participating bots.

## User gates
Return to the caller without proposals when:
- The window holds too little activity to show patterns: report that.

When a key source is unavailable, report the gap and propose only from the evidence that is
available.

## References
- references/signals-and-evidence.md: read before collecting evidence. It lists the sources and
  what counts as evidence.
- references/layer-attribution.md: read before attributing patterns to layers.
- references/proposal-rules.md: read before writing any proposal. It sets the allowed targets and
  what every proposal needs.
- assets/proposal-template.md: read before writing a proposal.
- assets/retro-log-entry-template.md: read before writing a retro-log entry.
- assets/retro-report-template.md: read before writing the report. It is the output format.
