# Impact and fixes

Read when sizing the impact, and before writing the fix plan.

## Blast radius

- Who and what is affected: users, tenants, requests, data and downstream systems; read paths
  versus write paths.
- Since when, and whether it is growing, stable or recovering.
- Data integrity: lost, duplicated, corrupted or delayed data, and whether it can be repaired or
  backfilled.
- What is not affected, and why; this bounds the cause.
- Secondary effects: retries, backlogs, cost and alert storms.

## Mitigation versus permanent fix

- A mitigation, planned first, is the smallest safe step that restores service quickly and
  reversibly: a rollback, disabling a feature flag, failing over, shedding load, scaling, pausing a
  consumer. It does not have to explain the cause.
- The permanent fix removes the cause and the conditions that let it do harm, and adds the
  detection that would have caught it sooner: name the assertion, invariant or trace that would have
  fired at the onset, where it runs, and the alert that would have reached someone.
- Recommend a rollback when the onset matches a recent change, the previous version is known to be
  good, and rolling back is safe for data (no irreversible migration or format change in between).
- Recommend rolling forward when a rollback is unsafe or impossible (data or schema already
  migrated, dependencies moved on), when the fix is small, understood and quick to ship, or when the
  incident did not come from the latest change.
- For every step, state the change scope, the risk, who has to approve it, how to confirm it worked,
  and how to undo it.
