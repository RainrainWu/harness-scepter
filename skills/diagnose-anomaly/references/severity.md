# diagnose-anomaly severity guide

How to judge severity and urgency. Read this before judging severity, and again before setting the
urgency of the fix plan.

## Severity levels

Judge each criterion on its own; the highest level any criterion reaches sets the severity.

| Level | User impact | Scope | Data integrity | Security exposure |
|---|---|---|---|---|
| Critical | A core function is unavailable or returns wrong results | Most users or tenants, or every request on a path | Data is being lost, corrupted or exposed | An active breach, or an exposed secret or personal data |
| High | A core function is degraded, or a key feature is unavailable | One tenant, region, product or customer segment | Data is at risk: writes failing or queued, repair needed | An exploitable weakness with no sign of use |
| Medium | A secondary feature is degraded and a workaround exists | A few users, or internal users only | Data is delayed but complete | A weakness that needs hardening |
| Low | No effect that users can see | No users, or a single one | Not affected | None |

Duration adjusts the level:
- Raise it one level when the impact has continued for more than an hour without mitigation, or
  keeps recurring.
- Lower it one level when the impact has ended and nothing suggests it will recur.
- Never lower a data integrity or security exposure finding because it stopped: lost, corrupted or
  exposed data keeps its level.

## Ongoing and severe: return immediately

Return immediately, marked urgent, when the impact is still ongoing and any of these holds:
- Production down: a core function is unavailable or returns wrong results for most users.
- Data loss: data is being lost, corrupted or written wrongly, and the damage grows while it lasts.
- Security breach: active unauthorized access, or a secret, credential or personal data exposed.

Report what is known: the classification, the impact and its start time, the changes that line up
with the onset, and any reversible mitigation that is already evident, marked unconfirmed.

## Urgency

Severity sets how soon to act:
- Critical: now.
- High: today.
- Medium: within the current cycle.
- Low: backlog.

Confidence in the root cause, as the investigation grades it, decides what to do first:
- High (the confirming check passed): recommend the targeted mitigation and the permanent fix at the
  urgency the severity sets.
- Medium (the mechanism fits but is unconfirmed): recommend the safest reversible mitigation at that
  urgency, and the confirming check before any work on the permanent fix.
- Low: for critical and high, recommend a reversible mitigation of the symptom, such as rolling back
  the latest change or turning off a feature, without waiting for the cause. For medium and low,
  recommend collecting the missing evidence before any change.

At every level, the permanent fix waits for a confirmed cause.
