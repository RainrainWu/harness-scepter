---
name: wrap-up-cycle
description: Turns the progress of a cycle, or of a number of days (by default the last 7), into an update draft covering what shipped, what is in progress or at risk, the decisions made or pending and what comes next, has secretary collect the activity, marks what changed since the previous update, and returns the draft to the caller.
disable-model-invocation: true
effort: high
argument-hint: "[cycle | days] [audience]"
---

# wrap-up-cycle

## Goal
An update draft that shows its audience, in one skim, where the cycle landed and what needs them.
A misleading update is worse than none, and a blocker buried under progress is worse than a
missing win.

## Invariants
- Never post, send or publish the draft, because it goes out under the owner's name; return it.
- Never relabel the status secretary gives an item, because it judged it against the cycle
  commitment; when it conflicts with what you see, report the conflict.
- Never send secretary more than one task per run, because it updates its memory at the end of each
  task.
- Never state an item without a link to its source, or interpretation as fact, because readers act
  on the update without checking it.

## Contract
Inputs, from the caller: the teams or projects in scope; the cycle, or a number of days (default
the last 7); the audience; the previous update or its key points, if available.

Scope: committed cycle work only; exploratory ideas and uncommitted work stay out. Carryover only
for a cycle that ended within the window, each with secretary's cause; every scope change with
what was added or removed, and why.

Output: the draft in assets/weekly-update.schema.json with reviewer notes after a `---` line below
it, returned to the caller; this update's key points saved to the caller's memory, replacing the
previous ones: the period covered, each item's status, the open risks and asks, the pending
decisions and the next cycle focus.

User gates: stop and return to the caller when
- the scope or the audience is missing: list what is missing;
- a main source is unreachable and the draft would be misleading: report the gap instead of a
  partial update;
- the draft holds something that may be sensitive for the audience (customer-facing incidents,
  unannounced plans, people matters): finish it, put "Needs review before posting" on its first
  line and list why under the reviewer notes.

## Process
1. Send secretary one task at high effort with the scope, the window and the previous key points.
   Ask for its usual output, each item's status against the cycle commitment and each carryover's
   cause, plus the window's activity with links: tickets and status changes, pull requests merged,
   incidents, decisions made or pending, carryover and scope changes. With no previous update or
   key points, also ask for the state at the start of the window.
2. Decide what goes in with references/inclusion-criteria.md.
3. Mark each entry that changed against the previous update, else the saved key points, else the
   state at the start of the window: "(new)", or "(was <what the previous update said>)".
4. Write the draft with references/audience.md, then save the key points.

## Heuristics
- Prefer leaving out small fixes, ticket housekeeping and long threads, unless one changes a
  status, a risk or a decision.

## References
- references/inclusion-criteria.md: before deciding what goes in. What counts as progress and risk.
- references/audience.md: before writing the draft. Tone and depth per audience.
- assets/weekly-update.schema.json: before writing the draft. The output format.
