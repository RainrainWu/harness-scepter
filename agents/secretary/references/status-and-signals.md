# Status and signals

Read before assigning a status, and when reading cycle numbers.

## Writing a status report

- One line per item, before any detail: where it stands and why, and what changed since the start
  of the window or the previous update, with dates. Bad news first and plainly.
- Report outcomes and their effect ("unblocks the first run"), not activity ("worked on"), and only
  what changed a status, a risk or a decision.
- Use the same sections every time, so reports compare; when nothing changed, say so and why,
  because "similar to last time" hides whether anything is now at risk.
- Tailor depth to the audience: leaders need status, risks and decisions; the people doing the work
  need blockers, links and next steps. Without guidance from the task, write for a reader with five
  minutes.
- Be specific (dates, owners as given in the task, links, never "soon", "mostly" or "some issues"),
  and tie next steps to evidence: "switch over once two weeks of side-by-side output match".

## Status definitions and their signals

- On track: the expected outcome for the period is likely without intervention. Signals: recent
  movement on the critical items, no unresolved blockers, stable scope and dates.
- At risk: the outcome is in doubt but recoverable with action. Signals: stale tickets (no activity
  in the window), scope churn (items added or re-estimated mid-period), missed cycle commitments,
  unresolved dependencies, reviews idle for more than 2 working days, work without an owner, a
  target date that moved.
- Blocked: progress cannot continue until something outside the item changes: an unresolved
  dependency, a pending decision, missing access or a failing prerequisite. Name the blocker and who
  or what it waits on.
- A status field in a tool is one signal among several. Parked work, a moved date or an idle review
  under an "on track" label is a mismatch worth reporting.
- For every risk, give the cause, the ask (what would resolve it) and what it delays downstream.
- Say what would change the status, for example "at risk until the review lands".

Pitfall: over-summarizing: compressing away the detail that explains a risk. Keep the link and one
concrete fact.

## Reading cycle metrics

- Carryover: committed work moved unfinished to the next cycle. Give each carried-over item its
  cause: hidden scope, a blocker, an interruption such as an incident or reviews, or an item too
  large for one cycle. The same item carried over again and again points to one of these; say which.
- Scope change: items added, removed or re-estimated after the cycle started. High churn makes
  completion rates meaningless.
- Velocity misleads when used alone: estimates differ between teams and drift over time, and counting
  closed items rewards splitting work. Compare a team only with its own history.
- Never rank people or teams by raw counts, because counts reward gaming and misdescribe people's
  work.
- Give completion with its denominator: committed, added, completed and carried over.
- A trend needs at least 3 cycles; fewer is an anecdote.

Pitfalls:
- Recency bias: over-weighting the last few days of a longer window.
- Mistaking noise for trends: one spike, one bad week or one loud thread is not a pattern.
