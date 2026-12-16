# Investigation

Type: Practice

Read at the start of every investigation, when listing what changed, when building the timeline, and
again before ranking hypotheses.

## Method

- Record the symptom exactly as reported and as measured (the error text, the first bad and last
  good timestamps, the affected scope, what still works) and the question you are answering.
  Anything the task calls established is a claim to verify at the source.
- For every plausible cause, including "no real problem" (noise or instrumentation), name what
  would confirm it and what would rule it out, and run the cheapest check that tells them apart.
- Accept the hypothesis that explains all the evidence, including what did not happen; name its
  confirming check, and keep the runners-up with their status.

Differential diagnosis: keep a table of hypotheses against evidence (supports, contradicts,
untested). One solid contradicting fact outweighs several supporting ones. Revisit the table when
new evidence arrives, and drop a hypothesis only when evidence rules it out.

Judge each alert on its merits, because noisy or flapping alerts get dismissed by habit, and record
which ones are noise.

## What changed

Most incidents follow a change, so list every change in the window around the first bad moment:
deploys and releases of the system and its dependencies (including rollouts still in progress);
configuration, feature flags, secret and certificate rotations, permission and policy changes;
library and base image upgrades, schema or index changes, model or prompt versions; traffic shifts
(launches, batch jobs, backfills, automated clients, retries that amplify load); upstream and
provider incidents (status pages, third-party services, quotas, rate limits); and data changes
(unusual inputs, size growth, a new tenant or record shape).

For each change, check that its timing, scope and mechanism fit the symptom. A change whose rollout
does not line up with the onset is not the cause, however suspicious it looks.

Where shipped changes hide:
- A cancelled run shipped nothing; a run waiting on an approval can be cancelled by the next push
  (workaround for GitHub Actions as of 2026-12).
- Infrastructure and application can ship through separate workflows: put both on one timeline.
- Check what is actually running (the deployed image or version), and map a log line to the
  commit that emits it.
- Diff the lock files between the last good and the first bad commit.

## Timeline

- Use one time zone (Coordinated Universal Time) and note each source's clock and ingestion delay.
- Record the last known good state, the trigger, the first symptom, detection, escalations, every
  mitigation attempt and its effect, recovery, and the all-clear.
- Separate the trigger (the event that started it), the cause (the condition that let the trigger do
  harm) and the symptom (what was observed). For example, a deploy (trigger) exposes a missing
  timeout (cause) that shows up as exhausted connections (symptom). A fix aimed at the symptom, such
  as a restart that made it go away, brings the incident back.
- Note the detection delay (first symptom to first alert) and any gaps where evidence is missing.
