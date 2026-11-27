# Mitigation versus permanent fix

- A mitigation restores service quickly and reversibly: a rollback, disabling a feature flag,
  failing over, shedding load, scaling, pausing a consumer. It does not have to explain the cause.
- The permanent fix removes the cause and the conditions that let it do harm, and adds the
  detection that would have caught it sooner.
- Recommend a rollback when the onset matches a recent change, the previous version is known to be
  good, and rolling back is safe for data (no irreversible migration or format change in between).
- Recommend rolling forward when a rollback is unsafe or impossible (data or schema already
  migrated, dependencies moved on), when the fix is small, understood and quick to ship, or when the
  incident did not come from the latest change.
- For every step, state the change scope, the risk, who has to approve it, how to confirm it worked,
  and how to undo it.
