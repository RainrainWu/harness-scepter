---
name: tool-watch
description: Follows the caller's core tools by having tech-scout track their releases, deprecations, security advisories and end-of-life dates, the momentum of their alternatives, and replacement feasibility, and returns recommendations to the caller.
disable-model-invocation: true
effort: medium
argument-hint: "[scan | trends | replace <tool> <alternative> | size <tool> <target-version>]"
---

# tool-watch

## Boundaries
- Never post to external systems, open pull requests, upgrade or replace anything. Return the
  report to the caller.
- Cover only the core tools the caller passes; never add tools on your own.
- Delegate evaluation to tech-scout one task at a time, never in parallel, because it updates its
  own memory at the end of each task. Send at most 10 tools per task, in sequential batches.
- In size mode, leave the draft on the working branch tech-scout reports. Whether to open a pull
  request is the caller's decision.

## Inputs
Provided by the caller:
- The core tools with their current versions, and the confirmed alternatives for each, if any.
- The time window since the last run.
- An optional focus list.

## Process
Scan (default):
1. Send tech-scout one task at high effort with the tools and versions, the time window and any
   focus list. Ask for releases, deprecations, security advisories, end-of-life dates, and pricing
   or license changes: its usual entry per tool, plus current → latest version, change type, and
   end-of-support date.
2. Sort the results and choose each recommended action with references/classification.md.
3. When run inside the repository in the working directory, check the caller's versions against its
   lock files and report any that differ, so the caller can update its records. Skip this check
   elsewhere.
4. Write the report to assets/report.schema.json.

Trends:
1. Send tech-scout one task at high effort with the core tools, confirmed alternatives and time
   window. Ask for each alternative's momentum, core tool status changes, and proposals where none
   is confirmed.
2. Write the report to assets/report.schema.json, filling its trends section.

Replace <tool> <alternative>:
1. Send tech-scout one task at max effort with the tool, its current version, the alternative and
   the focus list, asking for a replacement assessment and, when the evidence is not first-hand, a
   bounded trial plan. No draft change.
2. Write the report to assets/report.schema.json, filling its replace-mode section.

Size <tool> <target-version>:
1. Run the steps in references/size-procedure.md through one tech-scout task at xhigh effort.
2. Write the report to assets/report.schema.json, filling its size-mode section.

## User gates
Stop and return to the caller when:
- The tool list or versions are missing: list what is missing. Do not look them up or assume them.
- Size mode is invoked outside a git repository: report that it must run in the target repository.
- Trends returns proposed alternatives: list them under "Alternatives to confirm"; they are followed
  only once the caller passes them back as confirmed.
- An item needs action but has no safe upgrade path, a replacement needs a hands-on trial, or any
  choice is irreversible or high-cost: list it under "Decisions that need a human call" and take no
  further step on it.

## References
- references/classification.md: read before sorting scan results. It defines the update types and
  the categories, the patch rule, and how a watchlist status maps to a recommended action.
- references/size-procedure.md: read before starting size mode. It holds the sizing steps and how to
  estimate effort.
- assets/report.schema.json: read before writing any report. It is the output format.
