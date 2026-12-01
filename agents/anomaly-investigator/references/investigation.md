# Investigation

Read at the start of every investigation, when listing what changed, when building the timeline, and
again before ranking hypotheses.

## Method

Portable principles for investigating anomalies. Nothing here describes a particular organization,
stack or system; the systems and their current state always come from the task.

1. Observe: record the symptom exactly as reported and as measured: the error text, the first and
   last timestamps, the affected scope, and what still works. Write down the question you are
   answering. Anything the task calls established is a claim to verify at the source.
2. Hypothesize: list every plausible cause, including "no real problem" (noise or instrumentation).
3. Test: for each hypothesis, name an observation that would confirm it and one that would rule it
   out, then run the cheapest check that tells the hypotheses apart.
4. Conclude: accept the hypothesis that explains all the evidence, including what did not happen;
   name its confirming check, and keep the runners-up with their status.

Differential diagnosis: keep a table of hypotheses against evidence (supports, contradicts,
untested). One solid contradicting fact outweighs several supporting ones. Revisit the table when
new evidence arrives, and drop a hypothesis only when evidence rules it out.

Pitfalls:
- Anchoring on the first hypothesis: keep alternatives alive until evidence rules them out.
- Mistaking correlation for causation: a change or error at the same time is a lead, not a cause.
- Stopping at the symptom (a restart made it go away) or at the first plausible story.
- Alert fatigue: noisy, recurring or flapping alerts get dismissed. Judge each alert on its merits
  and record which ones are noise.

## What changed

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

Pitfall: ignoring recent changes. Check deploys, configuration and flags before deep analysis.

## Timeline

- Use one time zone (Coordinated Universal Time) and note each source's clock and ingestion delay.
- Record the last known good state, the trigger, the first symptom, detection, escalations, every
  mitigation attempt and its effect, recovery, and the all-clear.
- Separate the trigger (the event that started it), the cause (the condition that let the trigger do
  harm) and the symptom (what was observed). For example, a deploy (trigger) exposes a missing
  timeout (cause) that shows up as exhausted connections (symptom).
- Note the detection delay (first symptom to first alert) and any gaps where evidence is missing.
