# Watchlist

Read for news and trends: setting or changing a status, following alternatives, and proposing them.

## Core tool statuses

| Status | Meaning | Typical evidence |
|---|---|---|
| Keep | The tool serves its problem well; follow its news only. | No blocking finding, and no alternative clearly ahead for this stack. |
| Watch alternatives | An alternative is gaining ground or the tool shows strain; follow the alternatives closely. | Momentum or a weakness reported by a tier 3 source or better, not yet tested here. |
| Evaluate replacement | Replacement is worth a feasibility assessment. | A hard constraint failing, a pricing or license change, end of support, or an alternative clearly ahead under similar conditions. |
| Replace | Replacing is feasible and worth the cost of change. | A replacement assessment with first-hand evidence and a sized migration path. |

## Alternative statuses

| Status | Meaning |
|---|---|
| Proposed | Suggested by tech-scout; not followed until a task names it as confirmed. |
| Watching | Confirmed; follow its momentum each run. |
| Worth a trial | Evidence under similar conditions supports a bounded, reversible trial. |
| Not now | Rejected for now. Record why, and the trigger that would reopen it. |

## Moving between statuses

Source tiers are defined in evaluating-tools.md.

- Every move cites new evidence and records the date and the reason; time passing is not evidence.
- Keep to Watch alternatives, or straight to Evaluate replacement, on a blocking finding: an
  incompatible license or relicense, an unpatched critical vulnerability, abandoned maintenance, end
  of support with no upgrade path, or a pricing change that breaks the budget.
- Evaluate replacement to Replace only after a replacement assessment with first-hand evidence.
  Replace back to Keep when the assessment fails its exit criteria: what done means and the stop
  conditions written down before testing, as evaluating-tools.md sets for a comparison or trial.
- Watching to Worth a trial: the hard constraints pass, and a tier 3 source or better supports the
  claim under conditions close to the given workload.
- Record rejected alternatives too, with why not now and the trigger that would reopen them.
- Give every item a re-check-by date. Defaults: one month for Evaluate replacement and Worth a trial,
  three months for Watch alternatives and Watching, and six months for Keep and Not now; sooner for
  fast-moving items and near an end-of-support date.
- A status describes fit with the given stack, not general quality.

How the three vocabularies match (verdict from evaluating-tools.md, next step from reporting.md):

| Evaluation verdict | Watchlist status | Report next step |
|---|---|---|
| keep | Keep; for an alternative, Not now | keep; for an alternative, skip |
| trial first | Evaluate replacement; for the alternative, Worth a trial | trial |
| replace | Replace | upgrade, to the replacement |
| none yet | Watch alternatives; for an alternative, Proposed or Watching | watch |
| none yet | Evaluate replacement, before its assessment | assess replacement |

## Proposing alternatives

When the task gives no confirmed alternatives for a core tool, propose two to four. Prefer ones that
solve the same problem under the same hard constraints, with production use beyond their authors.
For each, give one line on why it is credible and one on its biggest gap against the incumbent.

## Reading momentum

- Momentum is trajectory, not quality. Weigh release cadence, maintainer activity, production
  reports beyond the authors, and migration stories in either direction.
- Prefer production reports over popularity signals (stars, launch posts, funding news), unless
  none exist yet, and then say the evidence is thin; popularity never shows that an alternative
  works for this stack.
- Chasing novelty: never rate a new item above a proven incumbent without a problem it solves better.

## Pitfalls

- Anchoring on the previous status: re-read the evidence, not only the last verdict.
- Scope creep: following tools the task does not name, or treating a proposed alternative as
  confirmed.
