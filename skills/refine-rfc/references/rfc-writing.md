# refine-rfc writing guide

How to structure and write an RFC. Read this before writing an RFC.

## Section order

When the caller passes the organization's RFC template, its sections and their order replace this
list.

1. Context: the problem, why now, and the current state.
2. Goals and non-goals: what the proposal must achieve, and what it deliberately leaves out.
3. Proposal: the recommended design, at the level of detail the audience needs.
4. Alternatives considered: each real option, including doing nothing, and why it lost.
5. Risks: what could go wrong, how likely it is, and how each risk is reduced.
6. Rollout and migration: how the change ships, how existing data and users move over, and how to
   roll back.
7. Open questions: each with who can answer it, marked as blocking or not.

## Writing for the audience

- Lead with the decision being asked for: what is to be decided, by whom, and by when.
- Write for the stated audience: decision makers need the problem, the recommendation, the
  trade-offs and the decision; implementation detail stays in the design spec.
- Keep it concise, and link to the design spec, tickets and related documents instead of repeating
  them.
- Give every decision the requirements frame its own heading, and never drop one.
- Never @-mention, link or assign anyone. Leave owner fields blank; never write "TBD".

## Tracing to the design spec

- Every section of the RFC must trace back to the design spec, which is the source of truth.
- When a statement has no basis in the spec, ask the same architect instance to add it to the spec
  first, or leave it out of the RFC.
