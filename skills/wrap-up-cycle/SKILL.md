---
name: wrap-up-cycle
description: Turns the progress of a cycle, or of a number of days (by default the last 7), into an update draft covering what shipped, what is in progress or at risk, the decisions made or pending and what comes next, has secretary collect the activity, marks what changed since the previous update, and returns the draft to the caller.
disable-model-invocation: true
effort: high
argument-hint: "[cycle | days] [audience]"
---

# wrap-up-cycle

## Boundaries
- Return the draft to the caller. Never post, send, or publish it.
- Delegate collection to secretary in a single call per run, because it updates its own memory at
  the end of each task.
- Link every item to its source; separate facts from interpretation.
- Leave out exploratory ideas and work that is not committed to the cycle.

## Inputs
Provided by the caller:
- The teams or projects in scope.
- The cycle, or a number of days. Default: the last 7 days.
- The audience.
- The previous update or its key points, if available.

## Process
1. Send secretary one task at high effort with the scope, the cycle or the days as the time window,
   and the previous update's key points when there are any. Ask for its usual output, with each
   item's status judged against the cycle commitment and the cause of each carryover, plus the
   activity in the window: tickets and their status changes, pull requests merged, incidents,
   decisions made or pending, carryover, and scope changes, each with links. With no previous update
   or key points, also ask for the state at the start of the window.
2. Apply references/inclusion-criteria.md to decide what goes in, keeping secretary's status labels.
3. Compare with the previous update, the key points the last run saved in the caller's memory, or
   else the state at the start of the window, and mark each entry that changed: "(new)", or
   "(was <what the previous update said>)".
4. Write the draft to assets/weekly-update.schema.json, adjusting tone and depth with
   references/audience.md, and put the reviewer notes after a `---` line below the draft.
5. Save this update's key points to the caller's memory, replacing the previous update's, so the
   next run can compare: the period covered, each item's status, the open risks and asks, the
   pending decisions, and the next cycle focus.

## User gates
Stop and return to the caller when:
- The scope or the audience is missing: list what is missing.
- A main source is unreachable and the draft would be misleading: report the gap instead of
  writing a partial update.
- The draft contains something that may be sensitive for the audience (customer-facing incidents,
  unannounced plans, people matters): finish the draft, but put "Needs review before posting" on
  its first line and list why under the reviewer notes.

## References
- references/inclusion-criteria.md: read before deciding what goes in. It covers what stays out,
  keeping secretary's status labels, and how to present carryover and scope changes.
- references/audience.md: read before writing the draft. It sets the tone and depth for each
  audience.
- assets/weekly-update.schema.json: read before writing the draft. It is the output format.
