# Output format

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
