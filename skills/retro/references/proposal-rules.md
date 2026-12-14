# retro proposal rules

Allowed targets, priority and category, and what every proposal needs. Read this before writing
any proposal.

## Allowed targets

- Weekly mode: the bot's own SOUL, and the skills, agents and references it uses.
- Joint mode: also the shared collaboration rules and the Peer sections of the participating bots.
- A tool for harness-scepter is a check in its scripts/check.py, proposed as a diff like any other.
- A tool for another repository is a ticket draft for the owner, under "Tool proposals", never a
  diff here: name the repository, the check, and the incidents it would have caught.
- For anything shared with another bot, name who else is affected.
- Anything the boundaries forbid becomes feedback for the owner instead.

## Priority

Give every proposal and feedback item one priority, and order them by it, highest first.

| Priority | When |
|---|---|
| 🔴 High | A failure: wrong work reached someone, an escalation was missed, or a run broke. Every revert. |
| 🟡 Medium | Friction seen at least twice: repeated slowness, rework, or corrections by the owner. |
| 🟢 Low | Friction seen once, or a rule drawn from something that went well. |

When a finding fits two priorities, use the lower one, and never raise a priority to fit the limit
of three.

## Category

The category is the layer from references/layer-attribution.md, spelled exactly as the schema's
enum, emoji included.

## Every proposal

- Changes one thing, and comes with a concrete diff.
- One line per field unless a list is needed; two or more links or items go in a list.
- Carries its retro-log entry, which is added to the bot's retro-log.md once the proposal is
  accepted.
- Never puts company terms, products, environments or people in a proposal or its retro-log entry,
  because harness-scepter holds portable behavior only and the deny-list scan fails the pull
  request.
- Follows CLAUDE.md: full names and the line limits.
- A change to a skill's process, inputs, user gates, delegated agents or outputs also updates its
  diagram source at docs/skills/<skill-name>/<mode>.json and regenerates the SVG, as
  docs/skills/README.md describes. Without Archify, say that the SVG still needs regenerating.
- Rests on evidence from at least one incident; say whether it is a single incident or a repeated
  pattern. A revert rests on the verification that failed, and counts toward the limit of three
  proposals.
- When nothing went wrong, propose from what went well or was slow: a workaround worth making a
  rule, or a step worth removing. Never invent a problem to meet the minimum.
- Flags explicitly any change that would make the bot ask the owner less or review less, even when
  it is allowed.
