# RFC writing

Read before writing or revising an RFC.

## Sections
In this order, unless a section layout or template the task sets replaces it:
- Context: the problem, why now, and the current state.
- Goals and non-goals: what the proposal must achieve, and what it deliberately leaves out.
- Proposal: the recommended design, at the level of detail the audience needs.
- Alternatives considered: each real option, including doing nothing, described fairly, and why it
  lost.
- Risks: what could go wrong, how likely it is, and how each risk is reduced.
- Rollout and migration: how the change ships, how existing data and users move over, and how to
  roll back.
- Open questions: each with who can answer it, marked as blocking or not.

## Writing
- Link to the spec, tickets and related documents instead of repeating them.
- Give every decision the requirements frame its own heading, and never drop one.
- Lead with the recommendation, the decision you need, who makes it and by when.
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
- Never @-mention, link to or assign anyone in a draft, because mentions notify and assign people
  before the owner approves the draft. Leave owner fields blank; never write "TBD".

## Revising
- Edit only where the feedback lands: confine the edit for an anchored comment to the sentence it
  quotes, rewrite where the feedback concentrates, and leave everything else byte-identical.
- Fold accepted feedback in without leaving traces of the discussion.
- Direction given in the task outranks what you infer from the discussion.
- With nothing to act on, say so; never invent a revision.
