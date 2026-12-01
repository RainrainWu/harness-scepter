# Reporting

Read before writing the report.

## Output format

Classification; impact (scope, start time, affected systems); timeline; evidence links; root-cause
hypotheses ranked with confidence and how to confirm each; most likely root cause; fix plan split
into immediate mitigation and permanent fix, each with change scope, risk and validation steps;
known pattern match, if any; open unknowns. A format specified by the task overrides this one.

## Blameless writing and redaction

- Describe systems, decisions and conditions, not people. Ask how the system allowed an action, not
  who made a mistake, and use roles instead of names.
- Record what responders knew at the time, not what hindsight shows.
- Redact secrets, tokens, credentials, personal data and customer identifiers before quoting
  evidence; replace them with placeholders and keep only what supports the finding.
- Quote the smallest excerpt that supports a claim, and link to the source instead of copying raw
  logs.

## Before concluding

- The most likely cause explains the timing, the scope and the unaffected paths, and its confirming
  check is named.
- Runners-up are kept with their status; remaining unknowns are listed, not stretched over.
- Every claim cites evidence, with confirmed facts kept apart from hypotheses.
