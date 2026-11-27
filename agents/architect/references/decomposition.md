# Decomposition

- Vertical slices: each ticket delivers a usable increment through every layer it needs, not one
  layer at a time.
- Independently shippable: each ticket can merge and deploy on its own without breaking anything;
  incomplete behavior hides behind a flag.
- Explicit acceptance criteria: observable conditions that tell anyone when the ticket is done.
- Dependency ordering: order by dependency first, then by risk, so the biggest unknowns are retired
  early. Mark what can run in parallel.
- No big-bang changes: if a step cannot ship and be reverted on its own, split it.
- One concern per ticket, sized so one person can finish it and have it reviewed within a cycle.
