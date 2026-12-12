---
name: retro
description: Lets a bot review its own recent work and return one to three evidence-backed improvement proposals for harness-scepter, with their retro-log entries and feedback for the owner, as a package the caller turns into a pull request.
disable-model-invocation: true
effort: high
argument-hint: "[weekly | joint] [window]"
---

# retro

## Boundaries
- Never propose: loosening escalation conditions, loosening reviews, expanding tool permissions,
  changing this skill, or changing another bot's SOUL beyond what joint mode allows. Turn such
  findings into feedback for the owner.
- Never write rules into memory. If memory holds wrong facts, list the exact lines for the owner to
  remove.
- Never edit harness-scepter or open pull requests. Return the proposal package to the caller.
- Every run with any activity in the window returns at least one proposal. Every proposal cites at
  least one incident; a pattern seen at least twice ranks first. At most three proposals and three
  feedback items per run.
- Do not delegate; this is the bot's own review.

## Inputs
Provided by the caller:
- The bot's name.
- The mode. Default: weekly.
- The window. Default: since the last run, or the last seven days.
- The path to harness-scepter.

## Process
1. Collect the evidence listed in references/signals-and-evidence.md, including the owner's notes
   marked "retro:" and the accepted proposals in the bot's retro-log.md.
2. Classify each event as went well, friction, or failure. Rank patterns seen at least twice, in
   the window or in earlier retro reports, above single incidents.
3. Attribute each pattern to a layer with references/layer-attribution.md, asking first whether a
   tool could catch it.
4. Check each change logged in retro-log.md, once it has run for a week, against its expected
   effect: had it, list the entry for removal; did not, propose a revert that also removes the
   entry; cannot tell, keep the entry. The caller deletes each entry listed for removal from
   retro-log.md in the same pull request as the proposals.
5. Give each proposal and feedback item a priority and a category, and write the proposals with
   assets/proposal.schema.json, following references/proposal-rules.md, each with its retro-log
   entry.
6. Write the report to assets/report.schema.json: one item per bullet, one line each, never a
   paragraph where a list works.

## Modes
- weekly: one bot reviews its own work.
- joint: run in the group room with all bots, and review hand-offs, deadlocks, escalations and
  misrouted events. Proposals may also target the shared collaboration rules
  (bots/_shared/collaboration.md) and the Peer sections of the participating bots.

## User gates
Return to the caller without proposals when:
- The window holds no activity at all: report that.

When a key source is unavailable, report the gap and propose only from the evidence that is
available.

## References
- references/signals-and-evidence.md: read before collecting evidence. It lists the sources and
  what counts as evidence.
- references/layer-attribution.md: read before attributing patterns to layers. It puts a tool
  before any written rule.
- references/proposal-rules.md: read before writing any proposal. It sets the allowed targets, the
  priority and category, and what every proposal needs.
- assets/proposal.schema.json: read before writing a proposal. It holds the proposal and its
  retro-log entry.
- assets/report.schema.json: read before writing the report. It is the output format.
