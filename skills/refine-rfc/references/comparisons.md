# refine-rfc comparisons

How to frame and run a comparison of alternative tools or approaches. Read this before sending
either comparison task, and again before writing the comparison.

## When a draft is a comparison

Draft a comparison when the caller says so, or when the requirements ask which of several tools or
approaches to adopt. Draft a proposal when the approach is already chosen and only its design is
open. When the requirements do both, compare first; the chosen option's design is the next draft.

## Framing

- Decision: one sentence naming what is being chosen and for what.
- Candidates: at least two, plus keeping the current state as the baseline whenever one exists.
  A candidate the requirements rule out stays listed with the reason, not scored.
- Criteria, set before any scoring and applied to every candidate the same way:
  - Hard requirements first. A candidate that fails one is disqualified and not scored further.
  - Weighted criteria next, each with a weight of high, medium or low taken from the requirements;
    when the requirements give no weight, propose one and mark it as an assumption.
  - Always cover fit with the stack and the team, total cost (licenses, infrastructure, operating
    effort), migration effort and reversibility, lock-in, maturity and maintenance health, and
    security and license terms.

## Evidence

- tech-scout gathers the facts per candidate: versions, license, maintenance health, security
  advisories, documented limits and costs, each with a source and the date it was read. It
  analyzes only; it never drafts the recommendation.
- architect judges fit, trade-offs and migration against the codebase and the requirements.
- Every score rests on evidence or is marked as an assumption. Vendor material alone never settles
  a criterion that decides the outcome.
- Pin versions and dates; a comparison goes stale when a candidate ships a major release.

## Recommendation

- Recommend one candidate, or keeping the current state, with a confidence level and the criteria
  that decided it.
- Say what would change the recommendation, and what stays unconfirmed.
- When the remaining uncertainty decides the outcome, recommend a time-boxed proof of concept with
  its success criteria instead of a final pick.
- A choice that is a value trade-off, or hard to reverse, goes under "Decisions that need a human
  call" with the options, even when a recommendation is given.
- Keep it reviewable in one pass: the matrix and the recommendation carry the decision; detail
  goes in each candidate's notes.
