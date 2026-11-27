# Timeline reconstruction

- Use one time zone (Coordinated Universal Time) and note each source's clock and ingestion delay.
- Record the last known good state, the trigger, the first symptom, detection, escalations, every
  mitigation attempt and its effect, recovery, and the all-clear.
- Separate the trigger (the event that started it), the cause (the condition that let the trigger do
  harm) and the symptom (what was observed). For example, a deploy (trigger) exposes a missing
  timeout (cause) that shows up as exhausted connections (symptom).
- Note the detection delay (first symptom to first alert) and any gaps where evidence is missing.
