# plan-issue breakdown principles

How to split the work into sub-tickets. Read this before sending the design task, and pass these
principles to architect with it.

## Splitting

- Vertical slices: each ticket delivers something that can ship and be verified on its own,
  through every layer it needs.
- No big-bang changes: sequence migrations so that each step leaves the system working, and keep a
  rollback path for every step.
- Explicit dependencies: state what each ticket waits on, and keep as many tickets independent as
  possible so they can run in parallel.
- Consistent sizing: split anything too large to review in one pull request.
- One repository and one pull request per ticket: split work that spans repositories into one
  ticket per repository, linked by dependencies.

## Size and risk

Rate every ticket on both, so that the confirmation thresholds can be checked:
- Size: small (under a day), medium (up to a week) or large (longer). Split large tickets.
- Risk: high when it changes stored data, a shared contract, security or access, or anything hard
  to roll back; medium when it changes behavior users see and has a rollback path; low otherwise.
