---
name: tool-watch
description: Follows the caller's core tools by having tech-scout track their releases, deprecations, security advisories and end-of-life dates, the momentum of their alternatives, and replacement feasibility, and returns recommendations to the caller.
disable-model-invocation: true
effort: medium
argument-hint: "[scan | trends | replace <tool> <alternative> | size <tool> <target-version>]"
---

# tool-watch

## Goal
A report that tells the caller which core tools need action now or a plan, and whether an upgrade or
a switch is feasible. A missed security fix or end of life is worse than an extra item to plan, and
an irreversible choice made for the owner worse than asking.

## Invariants
- Never post to external systems, open pull requests, upgrade or replace anything, commit on the
  default branch or push, because each acts before the owner decides; size mode's draft stays on a
  local working branch.
- Never send tech-scout tasks in parallel, because it updates its memory at the end of each task.

## Contract
Inputs, from the caller: the mode, `scan` (default), `trends`, `replace <tool> <alternative>` or
`size <tool> <target-version>`; the core tools with their current versions and confirmed
alternatives; the time window since the last run; an optional focus list.

Scope: only the core tools the caller passes, never ones added on your own; an alternative is
followed only once the caller passes it back as confirmed.

Output: the report in assets/report.schema.json, each mode filling its section; in size mode, the
draft on the working branch tech-scout reports, where opening a pull request is the caller's call.

User gates: stop and return to the caller when
- the tool list or versions are missing: list what is missing; never look them up or assume them;
- size mode runs outside a git repository: say it must run in the target repository;
- trends proposes alternatives: list them under "Alternatives to confirm";
- an item needs action but has no safe upgrade path, a replacement needs a hands-on trial, or a
  choice is irreversible or high-cost: list it under "Decisions that need a human call" and take no
  further step on it.

## Process
Each mode ends by writing the report.

Scan:
1. Send tech-scout tasks in watch mode at high effort, in batches of 10 tools, with the tools and
   versions, the window and the focus list: releases, deprecations, security advisories, end-of-life
   dates and pricing or license changes, with each tool's version fields filled.
2. Sort the results and choose each action with references/criteria__classification.md.
3. Inside the repository in the working directory, check the caller's versions against its lock
   files and report any that differ, so the caller can update its records; skip this elsewhere.

Trends:
- Send tech-scout one task in watch mode at high effort with the tools, confirmed alternatives and
  window: each alternative's momentum, core tool status changes, and proposals where none is
  confirmed.

Replace:
- Send tech-scout one task in assess mode at max effort with the tool, its version, the alternative
  and the focus list: a replacement assessment and, when the evidence is not first-hand, a bounded
  trial plan. No draft change.

Size:
- Send tech-scout one task in upgrade mode at xhigh effort with references/method__size.md, the
  tool, its current version and the target version.

## Heuristics
None of its own: update types, categories and actions follow references/criteria__classification.md.

## References
- references/criteria__classification.md: before sorting scan results. Types, categories, actions.
- references/method__size.md: before size mode, sent with its task. Sizing steps and estimates.
- assets/report.schema.json: before writing any report. The output format.
