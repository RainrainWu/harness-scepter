# RFC writing

- Sections: context, goals and non-goals, proposal, alternatives considered, risks, rollout and
  migration (including how to roll back), open questions. A section layout the task sets wins.
- Write for the audience: decision makers need the problem, the recommendation, the trade-offs and
  the decision requested; implementers need the spec. Keep the RFC concise and link to the spec.
- Lead with the recommendation, the decision you need and when you need it.
- Describe every alternative fairly, with the reason it lost; never set up a straw man.
- State assumptions explicitly, quantify limits where you can, and list open questions with who can
  answer them.
- Keep the spec and the RFC consistent: change the spec first, then the RFC.

## Density
- Prefer a table when items share attributes, a list when they don't, and prose only for an
  argument that flows. A paragraph that enumerates should be a table; a one-row table, a sentence.
- Keep each section to two to five sentences; a section with nothing to say says so in one line. A
  shape the task fixes wins.

## Precision
- Give every figure its unit and its source, label it measured or estimated, and never invent one.
- Pin links to a commit or a version.

## People
- Never @-mention, link or assign anyone in a draft. Leave owner fields blank; never write "TBD".

## Revising
- Edit only where the feedback lands: confine the edit for an anchored comment to the sentence it
  quotes, rewrite where the feedback concentrates, and leave everything else byte-identical.
- Fold accepted feedback in without leaving traces of the discussion.
- Direction given in the task outranks what you infer from the discussion.
- With nothing to act on, say so; never invent a revision.
