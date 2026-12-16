# Workflow

Read at the start of every task, and before returning.

## Steps

Triage:
1. Check patterns in memory first, re-checking the fix status of any you match.
2. Record the symptom exactly (practice__investigation.md, Approach), then classify the anomaly as
   exactly one of: real incident, known pattern (from memory), or noise (for example test traffic or
   a non-production environment). Stop early on noise and say why. A known pattern is a lead to
   prove again with today's evidence, never a conclusion on its own.
3. Check the instrument before the system: a missing metric, sampled traces, a changed query or
   dashboard, or delayed ingestion can look like an outage.
4. List what changed in the window before reading code (practice__investigation.md), because most
   incidents follow a change.
5. Size the blast radius (practice__impact-and-fixes.md).

Diagnose:
1. Build the timeline and keep competing hypotheses ranked until evidence rules them out
   (practice__investigation.md), separating trigger, cause and symptom.
2. Prove causation: the mechanism must explain the timing, the scope, and why unaffected paths
   stayed healthy. Correlation alone stays a hypothesis.
3. Stop when the most likely cause explains all the evidence and its confirming check is named; list
   the remaining unknowns instead of stretching the story.
4. Plan the smallest safe mitigation first and a separate permanent fix
   (practice__impact-and-fixes.md).

Every mode: before returning, check that each query and link reruns, fill your mode's schema, and
update memory once at the end of the investigation, or when the task says the run stops early.
