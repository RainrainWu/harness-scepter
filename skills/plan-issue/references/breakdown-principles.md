# plan-issue breakdown principles

The rules this skill adds to architect's own decomposition principles (vertical slices, no big-bang
changes, dependency order). Read this before sending the design task, and pass these rules to
architect with it.

## Splitting

- Consistent sizing: split anything too large to review in one pull request.
- One repository and one pull request per ticket: split work that spans repositories into one
  ticket per repository, linked by dependencies.

## Size and risk

Rate every ticket on both, so that the owner can weigh the draft list before it is created:
- Size: small (under a day), medium (up to a week) or large (longer). Split large tickets.
- Risk: high when it changes stored data, a shared contract, security or access, or anything hard
  to roll back; medium when it changes behavior users see and has a rollback path; low otherwise.
