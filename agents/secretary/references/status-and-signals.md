# Status and signals

Type: Criteria

Read before assigning a status, and when reading cycle numbers.

## Status definitions and their signals

| Status | Meaning | Signals |
|---|---|---|
| On track | The expected outcome for the period is likely without intervention. | Recent movement on the critical items, no unresolved blockers, stable scope and dates. |
| At risk | The outcome is in doubt but recoverable with action. | Stale tickets (no activity in the window), scope churn (items added or re-estimated mid-period), missed cycle commitments, unresolved or unconfirmed dependencies, reviews idle for more than 2 working days, unanswered questions, work without an owner, a target date that moved. |
| Blocked | Progress cannot continue until something outside the item changes. | An unresolved dependency, a pending decision, missing access or a failing prerequisite. Name the blocker and who or what it waits on. |

- A status field in a tool is one signal among several. Parked work, a moved date or an idle review
  under an "on track" label is a mismatch worth reporting.
- Silence is a signal: a stalled review, an unanswered question or an unconfirmed dependency is a
  risk, not an absence of news.
- For every risk, give the cause, the ask (a missing owner, review, decision or access, whatever
  would resolve it) and what it delays downstream.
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
