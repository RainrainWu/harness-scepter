---
name: decision-brief
description: Maintains the priority brief that engineering planning reads, by having secretary trace business needs, roadmap changes and the work of upstream and downstream teams into causal and decision chains, and returns either the refreshed brief or a change note for a single event to the caller.
disable-model-invocation: true
effort: high
argument-hint: "refresh | event <link-or-description>"
---

# decision-brief

## Goal
A priority brief engineering planning can act on: what comes first, why, and what moved. A move
without a cause is worse than a stale order, and a side chosen in a conflict worse than both shown.

## Invariants
- Never post, edit the brief document or notify anyone, because the caller decides what
  circulates; return the brief or the note.
- Never start a second secretary instance in a run, because it updates its memory at the end of
  each task.
- Never reorder an initiative without a cause linked as a causal chain, because planning would
  chase noise; when nothing changed, keep the order and say so.
- Never choose a side when sources disagree, because the brief would hide a decision someone owns.
- Never state a claim without its source link, or an unconfirmed report as fact, because planning
  acts on the brief; unconfirmed reports go under signals to watch.
- Never judge people, because the brief circulates widely.

## Contract
Inputs, from the caller: the mode, `refresh` or `event <link-or-description>`; the scope (the
initiatives and teams to track); the current brief; the time since the last refresh; in event
mode, the triggering change.

Scope: exploratory ideas stay out unless they are on the roadmap or have an owner.

Output: refresh returns the full brief in assets/priority-brief.schema.json and saves its key
points to the caller's memory (each initiative's position, the causes of each move, the refresh
date); event returns a change note in assets/change-note.schema.json saying which priorities the
change affects and how.

User gates: stop and return to the caller when
- the scope is missing: say what is needed;
- sources conflict (say the roadmap document and an announcement disagree), or a change would stop
  or cancel engineering work already in progress: list it under "Decisions that need a human call";
- the brief holds something not meant for wide circulation (unannounced plans, people matters):
  finish it, put "Restricted: not for wide circulation" under each such section's heading and list
  it under "Restricted sections".

## Process
Refresh:
1. Send secretary one task in trace mode at high effort with the scope, the time since the last
   refresh and references/practice__causal-chains.md: collect the window's changes and trace their
   causal and decision chains, reporting every conflict with both links. With no current brief, ask
   instead for the current state of every initiative in scope, and say "first brief".
2. Rank the initiatives with references/criteria__prioritization.md.
3. Write the brief, marking each initiative that moved: "(new)", or "(was <previous position>)".
4. Save the key points.

Event:
1. Send secretary one task in trace mode at medium effort with the scope, the single change and
   references/practice__causal-chains.md, to trace it.
2. Write the change note.

## Heuristics
None of its own: source weight follows references/practice__causal-chains.md, which secretary
applies, and ranking follows references/criteria__prioritization.md.

## References
- references/practice__causal-chains.md: before either task, passed with it. How much each source
  counts.
- references/criteria__prioritization.md: before ranking. Criteria and ranking rules.
- assets/priority-brief.schema.json: before writing the brief. The output format.
- assets/change-note.schema.json: before writing a change note. The output format.
