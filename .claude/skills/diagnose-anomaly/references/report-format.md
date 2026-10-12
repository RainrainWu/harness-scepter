# Report format — the return contract

Return Markdown in exactly these sections and in this order. Keep it terse: one sentence per point, and each number shown once.

```markdown
## Anomaly — <one-line symptom>

### 1. Exact failure
- Error (verbatim): `<line>`
- Where: <repo>@<short-sha> · <workflow/job/step or service/span> · <run/task/trace id> · <env/account>
- When: <UTC timestamp> · last good <UTC/id> → first bad <UTC/id>
- Deterministic? <yes/no — evidence> · Scope: <only us | also main/other PRs/envs>

### 2. Candidates considered
| # | Hypothesis | Expected if true | Verdict |
|---|---|---|---|
| 1 | … | … | ✅ confirmed / ❌ ruled out (by <evidence>) / ❔ open |

### 3. Evidence
- <observation> — <source: command, query or link, pinned to SHA/ID>

### 4. Root cause and causal chain
<root cause> → <link> → <link> → <observed symptom>

### 5. Impact
- So far: <measured, with numbers and window>
- If left alone: <what breaks next, when, for whom>

### 6. Fix plan
1. <step> — owner: <Rain | team | upstream> — `<exact command>` or `<file:line>` / ticket title
2. …
Verify with: <the check that proves the fix worked>

### 7. Confidence
<high/medium/low> — would rise with: <the single missing check>
Blocked on: <login or access needed, or "nothing">
Memory: <identifier> — <new | +1 occurrence | status old → new | none>
```

## Rules for each section

- **§1:** if you could not read the original log or trace, say so here and stop at §2. Do not reason from a paraphrase.
- **§2:** list ruled-out candidates as well. "What we checked and it isn't" saves the next round.
- **§3:**
  - Every link must be reproducible: give the run, job or log query, or a permalink at a SHA.
  - Raw dumps stay out; quote at most ~5 lines.
- **§4:** every arrow needs evidence in §3. Mark any unproven link `(inferred)`.
- **§5:** separate "measured" from "estimated". Data loss and silent drops outrank noisy failures.
- **§6:**
  - Write cloud, GHA and state writes as literal commands for Rain. Never run them.
  - Put code changes as file:line plus intent; they belong in `/implement-issue`.
  - Prefer the fix in the repo we own when a stale or foreign dependency is involved. Name the foreign owner's option too.
  - Include rollback for anything touching prod.
- **§7:** "high" requires a check that could have disproved the root cause and didn't.

## When not to produce the full report

- **Blocked at any phase:** expired or missing access to a system the investigation needs. Stop there, and return the sections completed so far, unchanged by guesses. Add `Blocked on:` with the system and the exact `!` grant command. The skill relays it, Rain runs the command, and the same agent resumes.
- **The anomaly is expected behaviour:** for example, a dry run, a documented limit, or a deliberate deletion. Return §1, §3 and a one-line explanation, with no fix plan.
