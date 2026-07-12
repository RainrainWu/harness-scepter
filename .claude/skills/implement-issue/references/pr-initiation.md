# PR initiation path

Entered when no open PR exists for the ticket. The main thread has already completed: ticket selection, repo selection, and ticket + Sentry context read.

## Phase 1 — Plan (arch-designer, foreground, read-only)

Spawn **`arch-designer`** with: repo path, `CLAUDE.md`/`README.md` instruction, full ticket context, Sentry root-cause if any, code-only constraint (Rule 6). Request: step-by-step plan, critical files, Makefile targets, risks. Also instruct it to **flag open questions** — ambiguities in the ticket, trade-offs with no obvious winner, design choices that meaningfully affect scope or behaviour. Instruct it to **not write any files** — produce the plan only.

Relay plan for visibility. **Stop if plan requires infra.**

### Phase 1b — Clarify (only if the plan has open questions)

If the arch-designer flagged uncertainties or trade-offs, present them via `AskUserQuestion` before proceeding. Rules:

- **One question per decision.** Each question gets its own `AskUserQuestion` call (batch up to 4 questions in one call if independent).
- **Provide just enough context.** For each question: state the trade-off in one sentence, list the options with a brief pro/con or consequence, and recommend one if the planner leaned a direction. Don't dump the full plan — the user already saw it.
- **Skip when clear.** If the plan has no flagged questions, proceed directly to Phase 2. Don't invent questions or ask for blanket approval — this is not a plan gate.

Fold the user's answers into the plan context passed to Phase 2.

## Phase 2 — Implement (code-implementor, foreground)

Spawn **`code-implementor`** with a prompt pointing at `references/implementer-brief.md` (follow it exactly) plus: repo, branch name, plan + critical files, full ticket context, Sentry root-cause. It will create the worktree, classify the change type, implement, run Makefile checks, stage — and return the brief's contract. It does **not** commit, push, or open a PR.

On return: render the **changed-files table** (File · Status · +Added · -Removed; auto-generated files as `(auto-generated, not shown)`), then show the meaningful code diff (`git -C <worktree> diff "origin/<default>"..HEAD`), excluding lockfiles and generated artifacts. If blocked → surface verbatim, stop, offer to re-run Phase 1.

## Phase 3 — Verify (quality-inspector, foreground)

Spawn **`quality-inspector`** with: worktree path, repo, branch name, the diff from Phase 2. Ask it to review the staged changes for correctness, security, test coverage, and repo-fit — and return a concise quality report (findings by severity, overall verdict). It does **not** commit or push anything.

Append the quality report below the diff.

**If verify surfaces any concerns, loop back to Phase 2** with the findings as fix scope (instruct the implementor to skip its worktree-setup step; stage on top of existing changes). Then return here and re-run verify. The gate is only reached once verify returns **✅ Ready to ship**.

## Gate: diff + quality report → commit

`AskUserQuestion` (`header: "Commit"`): **Commit + open draft PR** · **Commit, don't push** · **Refine** (re-run Phase 2 or Phase 1) · **Discard** (drop worktree + local branch).

## Commit, push, open draft PR

1. `git -C <worktree> -c commit.gpgsign=false commit -m "<proposed message>"`
2. If "don't push" → stop, report branch name.
3. Default branch: `gh repo view 9fin/<repo> --json defaultBranchRef -q .defaultBranchRef.name`
4. `git push -u origin <branch>`
5. Capture timestamp: `bash /Users/rainwu/Repositories/9fin/claude-workspace/.claude/skills/implement-issue/scripts/london-timestamp.sh`. `gh pr create --repo 9fin/<repo> --draft --base <default> --head <branch> --assignee rain-9fin --title "<title>" --body "<body>"`. Body opens with `> 🤖 This PR was initiated by Rain's Claude agent at <timestamp>.` + **Summary** (2–4 intent bullets) + **References** (Linear + Sentry links). Honour `.github/PULL_REQUEST_TEMPLATE.md` if present. The timestamp marks the cursor — review comments after it are new. **Summary bullets describe the idea and intention only** — do not name specific classes, functions, methods, or variables from the diff. Reviewers read the code for the "what"; the description carries the "why".
6. **Apply labels.** Follow `references/pr-labels.md` (repo-guarded — no-op unless `<repo>` is `search-infra-connector`).
7. `git -C <repo> worktree remove <worktree-path>` (keep local branch).
8. Confirm: PR URL, draft status, local branch name, applied labels (if any).

Return to SKILL.md § Step 5 — verify runs automatically (no user prompt) as part of this same turn. Capture and hand back to the main thread: PR number, PR URL, `<repo>`, branch name, head commit SHA, and the `<timestamp>` used in Step 5 — the verifier needs those literals ([verify.md § Boolean benchmarks](verify.md#boolean-benchmarks)).
