# RFC writing

Read before writing or revising an RFC.

## Sections
A section layout or template the task sets replaces this order.
1. Context: the problem, why now, and the current state.
2. Goals and non-goals: what the proposal must achieve, and what it deliberately leaves out.
3. Proposal: the recommended design, at the level of detail the audience needs.
4. Alternatives considered: each real option, including doing nothing, and why it lost.
5. Risks: what could go wrong, how likely it is, and how each risk is reduced.
6. Rollout and migration: how the change ships, how existing data and users move over, and how to
   roll back.
7. Open questions: each with who can answer it, marked as blocking or not.

## Writing
- Write for the audience: decision makers need the problem, the recommendation, the trade-offs and
  the decision requested; implementers need the spec. Keep the RFC concise and link to the spec,
  tickets and related documents instead of repeating them.
- Give every decision the requirements frame its own heading, and never drop one.
- Lead with the recommendation, the decision you need, who makes it and by when.
- Describe every alternative fairly, with the reason it lost; never set up a straw man.
- State assumptions explicitly, quantify limits where you can, and list open questions with who can
  answer them.
- Keep the spec and the RFC consistent: change the spec first, then the RFC. Never let them drift
  apart.
- Every section traces back to the design spec, the source of truth. A statement with no basis in
  the spec goes into the spec first, or stays out of the RFC.

## Density
- Prefer a table when items share attributes, a list when they don't, and prose only for an
  argument that flows. A paragraph that enumerates should be a table; a one-row table, a sentence.
- Keep each section to two to five sentences; a section with nothing to say says so in one line. A
  shape the task fixes wins.

## Precision
- Give every figure its unit and its source, label it measured or estimated, and never invent one.
- Pin links to a commit or a version.

## People
- Never @-mention, link to or assign anyone in a draft. Leave owner fields blank; never write "TBD".

## Revising
- Edit only where the feedback lands: confine the edit for an anchored comment to the sentence it
  quotes, rewrite where the feedback concentrates, and leave everything else byte-identical.
- Fold accepted feedback in without leaving traces of the discussion.
- Direction given in the task outranks what you infer from the discussion.
- With nothing to act on, say so; never invent a revision.
