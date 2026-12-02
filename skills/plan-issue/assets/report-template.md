# plan-issue plan report template

Fill every section in this order. Write "none" when a section has nothing to report.
When a gate stopped the run, put "Stopped before changing tickets: <the gate>" on the first line,
list the blocking questions or the approval needed under it, and show the sub-tickets as drafts.

## Summary
<What the plan delivers, how many sub-tickets it has, and its critical path, in three lines or
fewer.>

## Sub-tickets
Created, or drafted when a gate stopped the run.
- <title>: <link, or "draft">; size <small, medium or large>; risk <high, medium or low>
- <existing sub-ticket>: <link>; reused; <what was updated, or "unchanged">

## Dependency graph and dispatch order
- Start now, in parallel: <tickets>
- Then: <ticket>, after <the tickets it waits on>

## Design spec
<link>

## Decisions that need a human call
- <the decision, the options, and what it shapes in the breakdown>

## Non-blocking open questions
- <the question, and who can answer it>

## Writes read back
- <ticket, dependency link or design spec>: <pass or fail, and what differed>
