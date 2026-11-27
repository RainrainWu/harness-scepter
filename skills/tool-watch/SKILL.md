---
name: tool-watch
description: Tracks releases, deprecations, security advisories and end-of-life dates for the core tools in a technology stack, has tech-scout evaluate them, and returns upgrade recommendations to the caller.
disable-model-invocation: true
argument-hint: "[scan | size <tool> <target-version>]"
---

# tool-watch

## Boundaries
- Never post to external systems, open pull requests, or upgrade anything. Return the report to the
  caller.
- Delegate evaluation to tech-scout in a single call per run, because it updates its own memory at
  the end of each task. For lists of more than 10 tools, send sequential batches of 10, never
  parallel calls.
- In size mode, leave the draft on the working branch tech-scout reports. Whether to open a pull
  request is the caller's decision.

## Inputs
Provided by the caller:
- The core tools with their current versions.
- The time window since the last run.
- An optional focus list.

## Process
Scan (default):
1. Send tech-scout one task with the tool list and current versions, the time window, and the focus
   list if there is one. Ask it to evaluate the releases, deprecations, security advisories and
   end-of-life dates in that window, and to return its usual entry for each tool plus three fields:
   current version → latest version, change type, and the end-of-support date where one is
   published.
2. Sort the results and choose each recommended action with references/classification.md.
3. When run inside the repository, check the caller's versions against its lock files and report
   any that differ, so the caller can update its records. Skip this check elsewhere.
4. Write the report with assets/report-template.md.

Size <tool> <target-version>:
1. Run the steps in references/size-procedure.md through one tech-scout task.
2. Write the report with assets/report-template.md, including its size-mode section.

## User gates
Stop and return to the caller when:
- The tool list or versions are missing: list what is missing. Do not look them up or assume them.
- Size mode is invoked outside a git repository: report that this mode must run inside the target
  repository.
- An item needs action but has no safe upgrade path, or any choice is irreversible or high-cost:
  list it under "Decisions that need a human call" and take no further step on it.

## References
- references/classification.md: read before sorting scan results. It defines the update types and
  the categories, the patch rule, and how a radar ring maps to a recommended action.
- references/size-procedure.md: read before starting size mode. It holds the sizing steps and how to
  estimate effort.
- assets/report-template.md: read before writing any report. It is the output format.
