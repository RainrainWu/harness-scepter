# Replacement assessment

How to judge whether replacing a core tool with a named alternative is feasible. Judge the
alternative on every dimension in evaluation-dimensions.md first; this file adds what is specific to
replacing an incumbent.

1. Name the trigger: the problem with the incumbent, what it costs today, and the smallest benefit
   that would justify switching. Doing nothing is always an option.
2. Check the hard constraints of the alternative before anything else; a failure ends the assessment.
3. Map the incumbent's surface that the stack actually uses (features, interfaces, data formats,
   integrations, limits) and mark each as covered, covered differently, or missing in the
   alternative. A missing feature the stack relies on is a blocker unless a workaround is sized.
4. Size the migration: code changes, data migration or index rebuilds, the side-by-side period,
   tests, and the rollout and rollback plan. Separate the hard-to-change contract (interfaces,
   endpoints, identifiers) from the swappable product.
5. Weigh reversibility: one-way changes (data formats, schemas, vector dimensions, managed-only
   features) need stronger evidence than choices you can undo.
6. Compare the cost of ownership at the expected scale: licenses, infrastructure, idle charges,
   operations and people's time, with the incumbent as the baseline.
7. Propose a bounded trial when the evidence is not first-hand: the decision it informs, the
   workload, the exit criteria, the stop conditions, the time box and the teardown. Follow
   running-comparisons.md.
8. Conclude with a verdict (replace, trial first, or keep), a confidence level, and what would change
   the verdict.
