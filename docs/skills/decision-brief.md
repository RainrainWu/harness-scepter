# decision-brief

Maintains the priority brief that engineering planning reads, by having secretary trace business needs, roadmap changes and the work of upstream and downstream teams into causal and decision chains, and returns either the refreshed brief or a change note for a single event to the caller.

Source: [`skills/decision-brief/SKILL.md`](../../skills/decision-brief/SKILL.md). How to read and regenerate these diagrams: [README](README.md).

Usage: `/decision-brief refresh | event <link-or-description>`

## refresh

![decision-brief refresh flow](decision-brief/refresh.svg)

## event

![decision-brief event flow](decision-brief/event.svg)
