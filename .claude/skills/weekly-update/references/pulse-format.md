# Pulse format — render, pick, post

## Per-project render

```markdown
## <Project Name>  ·  Target: <YYYY-MM-DD>  ·  Health: <current-health-or-—>

🚧 **Blockers**
- <TICKET-ID> <title> — <reason>

**This week**
- <verb-led intent bullet>
- <…>

**Next week**
- <verb-led intent bullet>
- <…>
```

- Omit the `🚧 **Blockers**` heading entirely when there are none.
- If a project returned no qualifying progress, render `_No qualifying activity in the window._` under `**This week**` — still eligible to post so the reviewer sees the honest picture.
- If a project has no open Rain-assigned issues, render `_Nothing queued — pick up new work or close the project._` under `**Next week**`.
- Do **not** include TICKET-IDs in the `**This week**` or `**Next week**` bullets; keep them in the Blockers list where they're anchors.
- The `**Next week**` section is included verbatim in the posted status update body — same three-section shape doubles for stakeholder-facing and personal-planning reads.

## Combined pick + health form

One `AskUserQuestion` call carries every remaining decision:

- **Question 1** (`header: "Post"`, `multiSelect: true`) — one option per project (labels `<n>. <short-name>` in the same order as Step 2), overflow via `Other`.
- **Questions 2..N** (`header: "Health"`, single-select) — one health question per project, phrased `Health for <short-name>?` with options **On track** / **At risk** / **Off track**. Map to Linear API values `onTrack` / `atRisk` / `offTrack`. Cap at 4 questions per call — if there are more than 3 projects, run the Post question in a first call, then chunk the Health questions into follow-up calls of up to 4 at a time.

If the user picks nothing in the Post question, stop cleanly with a `No updates posted.` line and never ask about health.

## Post each chosen project

1. Re-render its drafted body verbatim (one final look) — no further gate.
2. Call `mcp__linear__save_status_update` with `projectId`, `health` (from the combined form), and the drafted body (bullets + Blockers section as rendered).
3. Append `<project-name> → <status-update-url> (<health>)` to a running tally.

## Final summary line

Always: `Posted N/M projects: <name1> (<health1>), <name2> (<health2>). Skipped: <name3>. Blockers still open: <count> across <M> projects.`
