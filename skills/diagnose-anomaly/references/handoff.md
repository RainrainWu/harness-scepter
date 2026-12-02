# diagnose-anomaly handoff guide

How to write the ticket draft for the permanent fix. Read this before writing the ticket draft.

## What the draft contains

- Title: the fix in the imperative, naming the system and the condition, such as "Add a timeout to
  the export client's upstream calls".
- Summary of the root cause: the trigger, the cause and the symptom in two or three sentences, with
  the confidence and what confirmed it.
- Evidence: links to the alerts, queries, traces, logs, commits and dashboards that support the
  cause, each with one line on what it shows.
- Scope of the change: the components and files to change, and what is out of scope.
- Acceptance criteria: observable conditions that show the cause is gone, including the detection
  that would have caught it sooner.
- Risks: what the change could break, and how to undo it.
- Validation plan: a test that reproduces the failure, the checks before release, and the metric or
  alert to watch after release, with the values expected.

## What stays out

- Mitigation steps: they belong in the report. Refer to the report instead of repeating them.
- Blame: describe systems and conditions, not people, and use roles instead of names.
- Secrets, personal data and raw logs: redact them, and link to the evidence instead of pasting it.

## When the cause is not confirmed

Say so in the summary, and make the confirming check the first acceptance criterion.

The draft is returned in the report; never file it.
