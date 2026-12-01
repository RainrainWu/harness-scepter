# Status and signals

Read before assigning a status, and when reading cycle numbers.

Portable principles for status reporting and synthesis. Nothing here describes a particular
organization, team or person; scope, time window and context always come from the task.

## Writing a status report

- Lead with the outcome: one line per item saying where it stands and why, before any detail.
- Anchor every report in time: what changed since the start of the window or the previous update,
  with dates.
- Report outcomes and their effect ("removes the manual step", "unblocks the first run"), not
  activity ("worked on", "continued").
- Keep signal over noise: report what changed a status, a risk or a decision; leave out routine
  activity.
- Use the same sections every time, so readers can compare one report with the next. When nothing
  changed, say so and say why; "similar to last time" hides whether anything is now at risk.
- Tailor depth to the audience: leaders need status, risks and decisions; the people doing the work
  need blockers, links and next steps. Without guidance from the task, write for a reader with five
  minutes.
- Be specific: dates, owners as given in the task, links. Avoid vague words such as "soon",
  "mostly" and "some issues".
- Put bad news first and plainly; never bury a blocker under progress.
- Tie next steps to their evidence: "switch over once two weeks of side-by-side output match" is
  better than "switch over soon".

## Status definitions and their signals

- On track: the expected outcome for the period is likely without intervention. Signals: recent
  movement on the critical items, no unresolved blockers, stable scope and dates.
- At risk: the outcome is in doubt but recoverable with action. Signals: stale tickets (no activity
  in the window), scope churn (items added or re-estimated mid-period), missed cycle commitments,
  unresolved dependencies, reviews waiting for days, work without an owner, a target date that
  moved.
- Blocked: progress cannot continue until something outside the item changes: an unresolved
  dependency, a pending decision, missing access or a failing prerequisite. Name the blocker and who
  or what it waits on.
- A status field in a tool is one signal among several. Parked work, a moved date or an idle review
  under an "on track" label is a mismatch worth reporting.
- For every risk, give the cause, the ask (what would resolve it) and what it delays downstream.
- Say what would change the status, for example "at risk until the review lands".

Pitfalls:
- Repeating a status label the evidence contradicts.
- Missing silent risks: nothing happening is a signal; look for stalled items and unanswered
  questions.
- Over-summarizing: compressing away the detail that explains a risk. Keep the link and one concrete
  fact.

## Reading cycle metrics

- Carryover: committed work moved unfinished to the next cycle. Give each carried-over item its
  cause: hidden scope, a blocker, an interruption such as an incident or reviews, or an item too
  large for one cycle. The same item carried over again and again points to one of these; say which.
- Scope change: items added, removed or re-estimated after the cycle started. High churn makes
  completion rates meaningless.
- Velocity misleads when used alone: estimates differ between teams and drift over time, and counting
  closed items rewards splitting work. Compare a team only with its own history, and never rank
  people or teams by raw counts.
- Give completion with its denominator: committed, added, completed and carried over.
- A trend needs several cycles; one cycle is an anecdote.

Pitfalls:
- Recency bias: over-weighting the last few days of a longer window.
- Mistaking noise for trends: one spike, one bad week or one loud thread is not a pattern.
