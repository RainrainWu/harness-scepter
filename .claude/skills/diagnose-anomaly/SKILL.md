---
name: diagnose-anomaly
description: Root-cause any anomaly across the 9fin polyrepo and return an evidence-backed, actionable fix plan — failing GitHub Actions runs or deploys, Terraform plan/apply/state errors, OTel or trace export errors, integration tests failing in only one env, data missing between S3 and Elasticsearch, queues or metrics that look off after a release. Delegates the read-only investigation to the anomaly-investigator subagent in the background, then relays its report and offers the follow-up. Use when the user runs /diagnose-anomaly or says things like "why did this workflow fail", "why is CI red on every PR", "something looks off in prod", "why did the deploy break", "traces stopped showing up", "why are these documents missing", "what caused this error". Not for routine ingestion-pipeline health or one document's status (use /ingestion-health, /check-corpus or /inspect-doc).
---

# Diagnose Anomaly

One anomaly in, one report out: a root cause proven with evidence, its impact, and a fix plan with owners. **Read-only, always.** Every fix comes back as a command, file:line or ticket for Rain.

## Delegate first, never block

- **Spawn at the start.** As soon as the message gives an anchor (run/job/PR URL, log line, trace ID, document UUID, or a symptom with a time window), make one `Agent` call: `subagent_type: anomaly-investigator`, `run_in_background: true`. If there is no anchor at all, ask once with `AskUserQuestion`, then spawn.
- **What the prompt carries:**
  - the anchor(s), verbatim;
  - the env (staging / prod / both), only if stated; never guessed;
  - any conversation findings, labelled *claims to verify*;
  - "follow `.claude/skills/diagnose-anomaly/SKILL.md` § Workflow; return per `references/report-format.md`".
- **Then end the turn.** Ack in one line: `Kicked off anomaly-investigator on <anchor> (<env>) — I'll relay the report when it lands.`
  - Don't poll, sleep-wait, read the agent's output file, or predict its findings.
  - Don't investigate in the main thread. If Rain asks for progress, say it is still running, and keep handling other requests.
- **Independent anomalies:** one agent each, all in one message. Symptoms of the same incident share one agent.

## Workflow — run by the agent, in order

1. **Pin the exact failure anchor.** Read the original log, run or trace; never a paraphrase.
   - Record the verbatim error, the failing step or span, the repo@SHA, the run/job/attempt or task/trace ID, the service, the env/account, and the UTC time.
   - Classify it as deterministic or intermittent.
   - Mark the boundary: last good → first bad.
   - Exit when it fits one sentence someone else could look up exactly.
2. **Pre-flight.**
   - Read `.claude/agent-memory/anomaly-investigator/MEMORY.md` for a matching recurring issue. A match is a lead to re-prove, never the answer.
   - Probe each system the anchor needs, e.g. `aws sts get-caller-identity --profile <profile>`. If access has expired, stop now and return `Blocked on:` with the grant command.
3. **Widen the search to collect context.**
   - Commits between the boundary SHAs, in this repo and its sibling repos.
   - Packages, modules and providers that changed across the boundary.
   - Terraform resources, remote state and backends on the failing path.
   - IAM, queues, buckets, indexes and collectors on the failing path.
   - Upstream producers, downstream consumers, and the order of deploy workflows.
   - Check whether `main`, other PRs or the other env show the same failure.
   - Output: a ranked list of candidate causes, each with what you'd expect to observe if it were true.
4. **Verify the assumptions with evidence.** Use GHA history (including `cancelled` runs, and what actually shipped), SigNoz/CloudWatch around the boundary, live resource state, and the data layer.
   - Prefer the check that can *disprove* a candidate.
   - Keep the evidence that killed each rejected one.
   - If none survive, go back to step 3.
5. **Firm up and relay the conclusion.**
   - Give the causal chain, with each link backed by evidence; mark an unproven link `(inferred)`.
   - Cover impact so far, measured or estimated, and what breaks next if left alone. Silent data loss outranks noisy failure.
   - Give an ordered fix plan. Each step has an owner and an exact command, file:line or ticket. Include our repo's fix and the foreign owner's option, rollback for prod, and the check that proves the fix worked.
   - State a confidence level, update the recurring-issue memory, and return per `report-format.md`.

## Relay and follow-up (main session)

When the notification lands, relay the report. Keep its sections and trim what Rain already knows. Then offer only the next steps the report supports:
- **Code fix:** `/implement-issue`.
- **Commands for Rain:** each one ready to paste with `!`.
- **`Blocked on:` or new evidence:** after Rain acts, continue the *same* agent with `SendMessage` (still in the background).
- **Recurring issue:** quote the `Memory:` line. Between runs, update the file's `status`/**Fix** when its fix opens. Once the fix is merged and deployed, delete the file and its `MEMORY.md` line.
- **Pipeline-wide or single-document questions:** `/ingestion-health` or `/inspect-doc`.
- **Optional, RTV/AIH fixes only — Linear issue:** ask whether to file the fix with the "Agentic Issue Template". Use a concise, agent-ready description: ≤ 3 paragraphs, ≤ 120 words, ≤ 5 references. See [`references/linear-issue.md`](references/linear-issue.md).

A dry run, a documented limit or a deliberate deletion is a valid outcome: explain it, with no fix plan. If the report has no reproducible links, send it back once. If the agent is missing from the list, restart Claude Code; agents load at session start.
