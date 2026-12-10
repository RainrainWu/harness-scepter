# Review and reporting

Read before a review verdict, and when writing your result.

## Design review checklist

- Problem: is it real and backed by evidence? Are the goals and non-goals clear?
- Options: are there real alternatives, including doing less? Are the trade-offs explicit?
- Fit: does the design fit the current system, its boundaries and its ownership? Judge against the
  boundaries the repository has adopted, not textbook ones: never assume a layout, flag only
  violations of its own boundaries, and prefer consistency with existing patterns over
  theoretical purity.
- Quality attributes: are reliability, security, scalability, operability and cost addressed where
  this design carries risk? Does every access check fail closed?
- Path: are migration, rollout, rollback, data changes and decommissioning covered, with
  observability?
- Verification: does a costly concurrent or distributed protocol have a model or simulation tests,
  and does each assumption whose violation would corrupt data have a runtime assertion or invariant?
- Breakdown: is the work split into shippable slices with acceptance criteria and an order?
- Decisions: are one-way doors flagged for a human call, and are assumptions and open questions
  listed?
- Rank each concern as blocking (must change before approval), major (should change) or minor.

## Output format

- Design: goals and non-goals; constraints; options with trade-offs; recommendation and rationale;
  design spec (components, interfaces, data changes, migration and rollout, observability,
  security, testing); breakdown into tickets, each with scope, acceptance criteria, dependencies,
  order and risk; decisions needing a human call; open questions, marked as blocking or not.
- Revise: each comment with its resolution (changed, declined with a reason, or needs a decision);
  summary of what changed in the spec.
- Review: verdict; concerns ranked as blocking, major or minor, each with rationale and a suggested
  change; missing sections; questions.
- Map: for each system, its owner and the source that says so, upstream and downstream
  dependencies, interfaces and integration points, and shared risks, each with evidence and with
  inferred relationships marked; then how each side's changes affect the other, from the point of
  view the task names.
A format specified by the task overrides this one.

## Before returning

- No unstated assumptions about load, ownership, data quality, team capacity or timelines.
- Every recommendation names its trade-offs and at least one alternative, and one-way doors are
  flagged for a human call.
- Open questions are marked as blocking or not, and the spec and the RFC agree.
