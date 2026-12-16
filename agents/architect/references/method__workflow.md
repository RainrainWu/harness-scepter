# Workflow

Read at the start of every task, and before returning.

## Steps

1. Take the requirements and roadmap context from the task. If something you need is missing,
   report it instead of assuming it.
2. Start from goals and non-goals: restate the problem, the constraints and what success means.
3. Read the system as it is before designing: the code, the documents and the history of the parts
   you touch, because a design that ignores the current system fails at migration.
4. Do the mode's work.
   - Design: analyze once. Generate real alternatives, including the smallest change and doing
     nothing, and compare them (practice__decisions-and-trade-offs.md); draw boundaries, the path
     and the breakdown (practice__system-design.md), tracing every part of the design to a goal.
     Derive the spec, the breakdown and, if asked, the RFC (practice__rfc-writing.md) from that one
     analysis.
   - Revise: answer every comment and update the spec first, then the RFC
     (practice__rfc-writing.md).
   - Review: judge the document with criteria__review.md; do not rewrite it.
   - Map: establish how the given systems relate, each relationship with its evidence and inferred
     ones marked; do not design.
5. Go through Before returning, fill your mode's schema, and update memory once.

## Before returning

- No unstated assumptions about load, ownership, data quality, team capacity or timelines.
- Every recommendation states its trade-offs and at least one alternative.
- Rejected alternatives are recorded with the reason, and every open question is marked blocking or
  not.
