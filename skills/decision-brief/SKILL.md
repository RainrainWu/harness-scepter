---
name: decision-brief
description: Maintains the priority brief that engineering planning reads, by having secretary trace business needs, roadmap changes and the work of upstream and downstream teams into causal and decision chains, and returns either the refreshed brief or a change note for a single event to the caller.
disable-model-invocation: true
effort: high
argument-hint: "refresh | event <link-or-description>"
---

# decision-brief

## Boundaries
- Never post, edit the brief document, or notify anyone. Return the updated brief or change note to
  the caller.
- Use one secretary instance per run, because it updates its own memory at the end of each task.
- Link every claim to its source and separate facts from interpretation.
- Leave out exploratory ideas unless they are on the roadmap or have an owner. Unverified reports go
  under signals to watch, never as facts.
- Make no judgments about people.

## Inputs
Provided by the caller:
- The scope: the initiatives and teams to track.
- The current brief.
- The time since the last refresh.
- For event mode: the triggering change.

## Process
Refresh:
1. Send secretary one task at high effort with the scope and the time since the last refresh:
   collect the changes in that window and trace their causal and decision chains, reporting every
   conflict between sources with both links instead of resolving it.
2. Rank the initiatives with references/prioritization-framework.md.
3. Write the full brief to assets/priority-brief.schema.json, marking each initiative that moved:
   "(new)", or "(was <previous position>)".
4. Save the brief's key points to the caller's memory: each initiative's position, the causes of
   each move, and the refresh date.

On the first run, with no current brief, build the brief from scratch: ask secretary for the
current state of every initiative in scope instead of the changes, and say "first brief".

Event <link-or-description>:
1. Send secretary one task at medium effort with the scope and the single change, to trace following
   references/causal-chains.md.
2. Write a change note to assets/change-note.schema.json that says which priorities the change
   affects and how.

## User gates
Stop and return to the caller when:
- The scope is missing: say what is needed.
- Sources conflict (for example, the roadmap document and an announcement disagree): list them under
  "Decisions that need a human call" instead of choosing a side.
- A change would stop or cancel engineering work already in progress: list it under "Decisions that
  need a human call".
- The brief contains something not meant for wide circulation (unannounced plans, people matters):
  finish it, but put "Restricted: not for wide circulation" under each such section's heading and
  list it under "Restricted sections".

## References
- references/causal-chains.md: read before sending either task. It sets how much each kind of source
  counts, and that disagreements are reported, never settled.
- references/prioritization-framework.md: read before ranking the initiatives.
- assets/priority-brief.schema.json: read before writing the full brief. It is the output format.
- assets/change-note.schema.json: read before writing a change note. It is the output format.
