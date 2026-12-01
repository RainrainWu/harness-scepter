# diagnose-anomaly

Diagnoses an anomaly from an alert or a description, has anomaly-investigator classify it, assess its impact and find the most likely root cause, and returns a fix plan and a ticket draft for the permanent fix to the caller without ever acting on a running system.

Source: [`skills/diagnose-anomaly/SKILL.md`](../../skills/diagnose-anomaly/SKILL.md). How to read and regenerate these diagrams: [README](README.md).

Usage: `/diagnose-anomaly <alert-link-or-description> [environment] [time-window]`

![diagnose-anomaly flow](diagnose-anomaly/diagnose.svg)
