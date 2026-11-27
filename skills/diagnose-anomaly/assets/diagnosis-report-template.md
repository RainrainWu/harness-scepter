# diagnose-anomaly report template

Fill every section in this order. Write "none" when a section has nothing to report.
- When the anomaly is ongoing and severe, put "URGENT: ongoing and severe" on the first line, fill
  what is known, and write "not yet investigated" in the sections that depend on the root cause.
- When the anomaly is noise, fill only the classification, the evidence links, and the open unknowns
  and data gaps.

## Classification
<real incident, known pattern or noise>: <one-line reason>

## Severity and urgency
- Severity: <critical, high, medium or low>, set by <the criterion that reached it>
- Urgency: <now, today, within the current cycle or backlog>; <how confidence changed it>

## Impact
- Scope: <users, tenants, requests, data and downstream systems affected, and what is not affected>
- Start time: <first bad moment, in Coordinated Universal Time>; <growing, stable or recovering>
- Affected systems: <systems>
- Time window: <window>; <given, or inferred from the onset the investigation pinned>

## Timeline
- <time, in Coordinated Universal Time>: <event>; <link>

## Evidence links
- <link>: <what it shows>

## Root-cause hypotheses
1. <hypothesis>: confidence <high, medium or low>; <confirmed, likely, possible or ruled out>;
   confirm by <check>

Most likely root cause: <trigger, cause and symptom>

## Fix plan
Immediate mitigation:
- <step>
  - Change scope: <what changes>
  - Risk: <what could go wrong, and how to undo it>
  - Validation: <how to confirm it worked>

Permanent fix:
- <step>
  - Change scope: <what changes>
  - Risk: <what could go wrong, and how to undo it>
  - Validation: <how to confirm it worked>

## Ticket draft for the permanent fix
- Title: <title>
- Summary of the root cause: <summary>
- Evidence: <links>
- Scope of the change: <scope>
- Acceptance criteria: <criteria>
- Risks: <risks>
- Validation plan: <plan>

## Known pattern match
<the pattern from memory, and what differs this time>

## Decisions that need a human call
- <decision, such as a confirming test that would touch a running system, the options, and what it
  waits on>

## Open unknowns and data gaps
- <unknowns and unreachable sources; for missing source code, a recommendation to rerun inside the
  affected repository>
