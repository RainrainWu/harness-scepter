# CI tracking — Step 6

**When it runs:** after Step 5 whenever this turn **pushed a commit**: pr-initiation § Commit, pr-refinement R6, resolve-conflict RC6, or a CI-fix round below. It does not run when only the PR body, threads or labels changed. Each PR is tracked independently, and the main session never blocks: spawn every agent with `run_in_background: true`, ack in one line, and end the turn. Never poll and never read an agent's output file.

## C1 — Watch (`quality-inspector`, background)

Spawn it right after printing the Step 5 report. Literals: repo, PR number, head SHA, ticket ID. Brief:

> Read-only CI watch for PR #<n> in `9fin/<repo>` at head `<sha>`. Never re-run, cancel, approve or edit anything.
> 1. Run `gh pr checks <n> --repo 9fin/<repo> --watch --interval 30` with a 600000 ms Bash timeout. If it times out, re-run it. Stop after 60 minutes in total → `timed-out`.
> 2. Before and after watching, check `gh pr view <n> --repo 9fin/<repo> --json headRefOid`. If the head is no longer `<sha>`, stop → `superseded`.
> 3. Jobs waiting on an environment approval or still `pending` past the cap are **not** failures. List them as `waiting`.
> 4. For each failed check, read `gh run view <run> --repo 9fin/<repo> --job <job> --log-failed`. Record the run/job IDs and link, the failing step, and the first ≤5 error lines verbatim.
> Return the verdict (`green` | `failed` | `timed-out` | `superseded`), one line per check (`name · state · link`), then the failure details. No fixes, no opinions.

## C2 — Relay

- **`green`:** relay `✅ CI green on <short-sha> — <N> checks passed (<M> waiting on approval)`. Done.
- **`timed-out` / `superseded`:** relay one line saying which checks were still running, or the new head. Nothing else follows.
- **`failed`:** relay one line per failed check, then go to C3 in the same turn.

## C3 — Diagnose (`anomaly-investigator`, background)

Spawn **one** agent per PR, covering all of its failures. Literals: the C1 failure details verbatim, repo, PR number, head SHA, ticket ID and title, and the PR's changed files (`gh pr diff <n> --name-only`). Brief:

> Follow `.claude/skills/diagnose-anomaly/SKILL.md` § Workflow and return per `.claude/skills/diagnose-anomaly/references/report-format.md`. Treat the C1 details as anchors to re-read, not as conclusions. End with one line:
> `Scope: in-pr` — the failure is caused by this PR's diff, or can be fixed inside this PR with reasonable extra effort: same repo, no new design decision, no unplanned dependency upgrade.
> `Scope: out-of-scope — <pre-existing/environment | other team's resource | ambiguous spec or design | dependency defect | flaky infra>`.

## C4 — Route

Always relay the report: root cause, impact, advice, confidence and the `Memory:` line. Then:

- **`in-pr`:** start a **CI-fix round** (below) on the same branch, without asking. The Step 4 commit gate still applies.
- **`out-of-scope`:** `AskUserQuestion` (`header: "CI failure"`) with these options:
  - **Leave it** — no action.
  - **Draft a ticket** — I write the title and description; Rain creates it.
  - **Fix it in this PR anyway** — start a CI-fix round.
  - **Re-run failed jobs** — give `! gh run rerun <run-id> --repo 9fin/<repo> --failed`. Rain runs it, and C1 then watches again.
- **Loop guard:** at most **2** CI-fix rounds per PR per session. A third failure is routed as `out-of-scope — repeated failure after 2 fix rounds`.

## CI-fix round — pr-refinement with CI findings as the fix scope

Follow `pr-refinement.md` R1–R6 with these differences:

- **R1 (`arch-designer`):** the fix scope is the C3 report — the causal chain and the fix-plan steps owned by this repo. There are no review threads to fetch. The plan still surfaces open questions and design decisions for Phase 1b gating.
- **R2–R5:** unchanged: refinement worktree, `code-implementor`, `quality-inspector` verify, then the Push gate.
- **R6:**
  - Commit `fix: <TICKET-ID> fix failing <check-name> check`. Make no thread replies.
  - Post the summary comment as one line: `> 🤖 Refined by Rain's Claude agent at <timestamp> — fixed failing CI (<check-name>) in <short-sha>.`
  - Update the body timestamp (verb `refined`), then remove the worktree.
- **Afterwards:** run Step 5 using the refinement benchmarks (with an empty resolved-thread list), then Step 6 on the new head SHA.
