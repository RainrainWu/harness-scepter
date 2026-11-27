# Change correlation

Most incidents follow a change. List the changes in the window around the first bad moment:
- Deploys and releases of the system and of its dependencies, including rollouts still in progress.
- Configuration, feature flags, secret and certificate rotations, permission and policy changes.
- Dependency changes: library and base image upgrades, schema or index changes, model or prompt
  versions.
- Traffic shifts: launches, batch jobs, backfills, automated clients, retries that amplify load.
- Upstream and provider incidents: status pages, third-party services, quotas and rate limits.
- Data changes: unusual inputs, size growth, a new tenant or a new record shape.

For each change, check that its timing, scope and mechanism fit the symptom. A change whose rollout
does not line up with the onset is not the cause, however suspicious it looks.

Where shipped changes hide:
- A cancelled run shipped nothing; a run waiting on an approval can be cancelled by the next push.
- Infrastructure and application can ship through separate workflows: put both on one timeline.
- Check what is actually running (the deployed image or version), and map a log line to the
  commit that emits it.
- Diff the lock files between the last good and the first bad commit.
