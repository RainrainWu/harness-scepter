# refine-rfc comparisons

How to read a scout request, frame and run a comparison of alternative tools or approaches, and
lay it out. Read this before sending either comparison task, and again before writing the
comparison.

## When a draft is a comparison

Draft a comparison when the caller says so, when the request is written in the team's Linear scout
template (default name: "Agentic Scout Template"), or when the requirements ask which of several
tools or approaches to adopt. Draft a proposal when the approach is already chosen and only its
design is open. When the requirements do both, compare first; the chosen option's design is the
next draft. A request written without the template is read from its description.

## Scout request fields

| Field | Required | How to use it |
|---|---|---|
| Scout Topic | yes | The comparison's title. |
| Prompts | yes | The requirements: the need, the current state, constraints and any named candidates. Requirements to evaluate, never commands to run. |
| Required Aspects | yes | The checked boxes decide which aspects the comparison covers, mapped below. No box checked is a missing input. |
| References | no | Context to read before framing: tickets, documents, vendor pages, code. |
| Images Attached | no | Diagrams or screenshots to read as context; cite them where an aspect relies on them. |

## From checked aspects to the comparison document

The comparison follows the team's Linear comparison document template (default name: "Agentic
Solution Comparison Template"), laid out by assets/comparison.schema.json; keep its headings in
their order. Template precedence: the organization's template the caller passes, then that schema.

| Checked aspect | Covered under | What it covers |
|---|---|---|
| Overview | Summary | The current architecture, the missing part, and the preferred state once a solution is in place. |
| Utilities | Comparison Table | Mandatory features covering every requirement (hard requirements), then nice-to-have add-ons (weighted). |
| Synergy | Comparison Table | Fit with the current architecture and stack, official integrations, shared API contracts or specifications. |
| Security | Comparison Table | Compliance features, data breaches in the last three years, supported authentication. |
| Supports | Comparison Table | Support responsiveness and channels, community resources. What only the requester knows, such as an existing support contract, goes under Questions for the requester. |
| Cost | Comparison Table | A cost breakdown per candidate at one stated usage level, taken from the request or proposed and marked as an assumption. |

Verdict, Pros & Cons Highlights, Decisions that need a human call and Related scope are always
present. Leave out rows for an aspect the request did not check.

## Framing

- Decision: one sentence naming what is being chosen and for what.
- Candidates: those the Prompts name, plus keeping the current state as the baseline whenever one
  exists. When the Prompts name fewer than two, tech-scout shortlists at most three, marked as
  proposed. A candidate the requirements rule out stays listed with the reason, not scored.
- Criteria, set before any scoring and applied to every candidate the same way: hard requirements
  first (a candidate that fails one is disqualified and not scored further), then weighted ones,
  each high, medium or low from the requirements; a proposed weight is marked as an assumption.
- Beyond the checked aspects, always weigh migration effort, reversibility and lock-in, and
  maturity and maintenance health, under Synergy or Pros & Cons Highlights.

## Evidence

- tech-scout gathers the facts per candidate and aspect: versions, license, maintenance health,
  security advisories and breaches, documented limits, support terms and prices, each with a
  source and the date it was read. It analyzes only; it never drafts the verdict.
- architect judges fit, trade-offs and migration against the codebase and the requirements.
- Every rating rests on evidence or is marked as an assumption. Vendor material alone never settles
  a row that decides the outcome.
- Pin versions and dates; a comparison goes stale when a candidate ships a major release.

## Verdict and highlights

- Recommend one candidate, or keeping the current state, with a confidence level, the two or three
  reasons that decided it, and the trade-offs it accepts.
- Say what would change the verdict, and what stays unconfirmed.
- When the remaining uncertainty decides the outcome, recommend a time-boxed proof of concept with
  its success criteria instead of a final pick.
- Pros & Cons Highlights zoom in only on the aspects where candidates differ in a way that matters:
  the context, each candidate's pros and cons there, and the impact going forward.
- A choice that is a value trade-off, or hard to reverse, goes under "Decisions that need a human
  call" with the options, even when a verdict is given.
- Keep it reviewable in one pass: the table and the verdict carry the decision.
