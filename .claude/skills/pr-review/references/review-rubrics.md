# pr-review — review rubrics

One file, three PR types, plus the repo-rules step that applies to all of them. You have the PR metadata, diff, file list, and CI status from Step 4. Produce a single, scannable review **in chat**. Read-only — never write to GitHub.

Contents:
- [Step 0 — Respect the repo's own review rules](#step-0--respect-the-repos-own-review-rules) (always)
- [Type 1 — General code change](#type-1--general-code-change)
- [Type 2 — Dependency bump](#type-2--dependency-bump-renovate--dependabot)
- [Type 3 — Infra change](#type-3--infra-change-terraform--github-actions)
- [Severity tags & shared output rules](#severity-tags--shared-output-rules)

---

## Step 0 — Respect the repo's own review rules

**Do this before applying any type rubric.** Each 9fin repo sets its own conventions; honour them over generic advice, and never flag something the repo's own linter/formatter already owns.

### Bundled per-repo rules (check first)

If a file `references/<repo>.md` exists in this skill (where `<repo>` is the chosen repo), it is **that repo's primary review guidance** — follow it for most of the review. From such a file, follow:

- its **focus areas / headline checks**, and reproduce its required output format verbatim — its checklist (e.g. per-headline ✅/❌), its severity scale (e.g. 🔴/🟠/🟡/🟢), and its verdict vocabulary (e.g. `APPROVE / REQUEST_CHANGES / NEEDS_DISCUSSION`). The repo file governs the **shape** of the final review;
- any repo-specific concerns it names (e.g. Elasticsearch index/mapping sanity, ingestion-schema breaking changes, an SDK whose docs to check, PR-size limits).

**Then layer the matching PR-type rubric on top (additive).** The repo guidance is the base; the Type 1/2/3 section below adds depth the repo file usually doesn't spell out — dependency usage-impact + known-issues research (Type 2), or Terraform/GHA ref resolution against source (Type 3), or the correctness-first pass (Type 1). Fold those extra findings into the repo's required format rather than replacing it. Where the two genuinely conflict, the repo file wins.

Currently bundled: **`search-infra-connector.md`** and **`chat-retrieval.md`** (both mirror that repo's `.github/workflows/claude.yml` auto-review prompt — same ✅/❌ checklist, 🔴/🟠/🟡/🟢 severity scale, and `APPROVE / REQUEST_CHANGES / NEEDS_DISCUSSION` verdict). Both reference the OpenAI Agents SDK; if `/tmp/openai-agents-sdk` isn't present, consult the SDK docs via `WebFetch`/`WebSearch` or note you couldn't. The other workspace repos have no bundled file — fall back to tree-discovery below.

**Delivery override.** A bundled rule file may instruct posting to GitHub (`gh pr comment`, inline comments, "don't submit review text as messages"). Those instructions are for a different, write-capable reviewer. **This skill is read-only (SKILL.md Critical rule #1)** — ignore the post-to-GitHub delivery instructions and render the same review content **in chat** instead, keeping the file's checklist/verdict format.

### Repo files to read

For repos without a bundled rule file (or in addition to one), discover the repo's rules from its own tree. For the 5 workspace repos checked out under `~/Repositories/9fin/<repo>/`, use `Read`/`Glob` locally; for any other 9fin repo use `get_file_contents` (at the PR's head `ref`). Look for:

- **`CLAUDE.md`** — root *and* nested (e.g. `search-infra-connector/CLAUDE.md` is detailed and authoritative for that repo). Architecture/layering rules here are review criteria.
- **`CONTRIBUTING.md`** / `docs/` — explicit contribution and review norms.
- **`.github/PULL_REQUEST_TEMPLATE.md`** — the checklist the PR is expected to satisfy; check the PR body/diff actually meets it.
- **`CODEOWNERS`** — who is required to review the touched paths; note this in the verdict (you can't approve on their behalf).
- **`Makefile`** + linter/formatter config (`ruff`/`black`/`flake8` in `pyproject.toml`, `.eslintrc`, `.tflint.hcl`, `pre-commit-config.yaml`) — these own style. Don't raise nits a configured linter would catch; instead note if the PR likely fails `make lint`/`make test`.
- **`README.md`** — repo norms and the canonical onboarding doc per repo.

Apply what you find: weight the repo's stated rules above this file's generic guidance, call out PR-template items left unchecked, and mention required CODEOWNERS reviewers.

**Known per-repo notes (workspace repos):**
- `search-infra-connector` — has its own detailed `CLAUDE.md`; defer to it. ECS event-driven ES ingestion.
- `chat-retrieval` — `chat` / `retrieval` / `common` split; respect that layering.
- `document-extraction` — OCR/layout/table pipeline (Lambda + SageMaker + Step Functions).
- `aws-ssm-parameters`, `repos` — Terraform repos; see Type 3 and the env-parity note.
- Tooling varies by repo — `uv` (newer), Poetry (`make install`), or `requirements.txt` (older). Don't assume one; check before commenting on dependency mechanics.

---

## Type 1 — General code change

A normal code PR. Review in this priority order:

1. **Correctness bugs** — logic errors, off-by-one, wrong conditionals, unhandled `None`/null, mutation of shared state, async/await misuse, resource leaks (unclosed clients/connections), incorrect error handling, race conditions. Highest-value output.
2. **Security & data safety** — injection (SQL / ES query / shell), secrets committed, missing authz checks, unsafe deserialization, PII in logs, overly broad IAM/Terraform permissions.
3. **Tests** — does it add/adjust tests for new behaviour? Edge cases covered? Flag untested risky paths; don't demand tests for trivial changes.
4. **Repo-fit** — does it match this repo's patterns and the rules found in Step 0? Flag convention breaks, not style nits a linter owns.
5. **Simplification / reuse** — duplicated logic, an existing helper that already does this, dead code, needless complexity. Secondary to correctness.

Skip pure formatting/style the linter owns. Signal over volume — don't pad. If unsure something is a real bug, say so ("possible — depends on whether `x` can be empty") rather than asserting it.

**Output shape:**

```markdown
## Review — 9fin/<repo> #<num>: <title>

<author> · <base> ← <head> · +<add> −<del> across <N> files · CI: <pass/fail/pending>

**Summary.** 1–3 sentences: what the PR does and your overall read.

### 🔴 Blocking
- `path/to/file.py:120` — <issue and why it's wrong>. Suggest: <fix>.

### 🟡 Should-fix
- `path/to/other.py` — <issue>. <suggestion>

### 🔵 Nits
- `path/...` — <minor point>

### Tests
- <one line: adequate / gaps / none — and what's missing>
```

---

## Type 2 — Dependency bump (Renovate / Dependabot)

Lockfile churn is mechanical; a line-by-line read is near useless. What matters is **blast radius in our code** and **known problems with the new version**. Produce a risk verdict.

**Step A — Version deltas.** From the `get` body and `get_diff`, list every changed package with `from → to` and jump kind: **patch** (low risk), **minor** (features, occasional behaviour change), **major** (assume breaking until proven otherwise). Capture changelog links from the Renovate body. Note direct vs. transitive (lockfile-only) — transitive bumps are lower risk. Terraform provider/module version pins count as bumps too.

**Step B — Usage impact across the codebase.** Find how heavily we use each bumped package — this is the blast radius.
- Local repo (`~/Repositories/9fin/<repo>/`) → `Grep`/`Glob`. Otherwise → `search_code` with `repo:9fin/<repo>`, then `get_file_contents`.
- Look for: import sites (count + which subpackages), the actual APIs we call, manifest pins this bump crosses, and direct-vs-transitive. Summarise: *"Used in N files; we rely on `<api>`"* or *"No direct usage — transitive via `<parent>`."*

**Step C — Known issues from public discussion.** Use `WebSearch`, then `WebFetch` the authoritative hits, in order:
1. Official changelog / release notes for the `to` version — look for **BREAKING CHANGES** / migration sections.
2. Fresh GitHub issues against the `to` version (a flurry of new issues on a just-released version is a yellow flag).
3. Security advisories — a bump that *fixes* a CVE is a reason to merge; one that *introduces* a vuln is blocking.
4. Cross-reference: only issues touching the APIs Step B found we use actually matter. State "no notable issues surfaced for `<to>`" explicitly if clean — don't imply you skipped the search.

**Output shape:**

```markdown
## Dependency review — 9fin/<repo> #<num>

Renovate · <base> ← <head> · CI: <pass/fail/pending>

### Bumps
- **<pkg>** `<from>` → `<to>` (**minor/major/patch**, direct/transitive)

### Usage impact
- **<pkg>** — used in <N> files; we call `<api>`. <blast-radius read>
  - `path/to/file.py:42` — <how it's used>

### Known issues
- 🔴/🟡/🔵 <finding> — <source link>. Affects us? <yes/no — why>
- _No notable issues surfaced for `<to>`._  ← if clean

### Verdict — <🟢 good to go / 🟡 merge with care / 🔴 hold>
<2–4 sentences: overall risk and merge safety.>

**If not good to go — suggested resolution:**
- <pin to `<to-1>` until issue #123 is fixed; add a guard at `file:line`; bump our code to the new API; wait for `<to+patch>`.>
```

---

## Type 3 — Infra change (Terraform / GitHub Actions)

The real risk is **whether module sources and action references are correct, pinned to a ref that exists, and called with inputs the source actually accepts**. Resolve each reference against its real source in the `9fin` org. **Deliverable:** for anything used incorrectly, give the **URL to the source code** of that module/action at the referenced ref.

**Step A — Inventory.** From `get_diff`/`get_files`, list every external reference:
- **Terraform** — `module "<name>" { source = "..." }` with `?ref=<ver>`. Separate 9fin-internal (`git::https://github.com/9fin/<repo>//<path>?ref=`, `github.com/9fin/<repo>//<path>?ref=`) from public registry (`hashicorp/aws`, `terraform-aws-modules/...`). Note `required_providers` version changes.
- **GitHub Actions** — `uses:` lines. Separate 9fin-internal (`9fin/<repo>/.github/actions/<name>@<ref>`, reusable workflows `9fin/<repo>/.github/workflows/<file>@<ref>`) from third-party (`actions/checkout@v4`).

**Step B — Resolve against real source** (9fin-internal, `owner: "9fin"`):
1. **Validate the ref exists** — `list_tags`/`get_tag`/`list_releases` on `9fin/<repo>`. A nonexistent/moved ref is 🔴 (resolution fails at plan/run).
2. **Fetch the interface at that ref** — `get_file_contents` with `ref: "refs/tags/<tag>"`: TF module → `variables.tf` (+`outputs.tf`); GHA → `action.yml`/`action.yaml` inputs, or reusable workflow's `on.workflow_call.inputs`. Use `search_code` (`repo:9fin/<repo>`) if the path isn't obvious.
3. **Compare to how the PR calls it** — TF: every passed arg is a declared variable; required variables supplied; types match; no removed-at-this-ref variables/outputs. GHA: every `with:` key is a declared input; required inputs present; check assumed `permissions:`/`secrets:`.

For **public** modules/actions, just sanity-check the version pin exists/isn't yanked (quick `WebSearch`); deep-dive only on unusual inputs.

**Step C — Source URLs** (mandatory for anything used incorrectly; pin to the ref the PR uses, not `main`):
- TF 9fin module → `https://github.com/9fin/<repo>/blob/<ref>/<sub-path>/variables.tf`
- GHA 9fin action → `https://github.com/9fin/<repo>/blob/<ref>/.github/actions/<name>/action.yml`
- Reusable workflow → `https://github.com/9fin/<repo>/blob/<ref>/.github/workflows/<file>.yml`
- Public → Terraform Registry page or the action repo at the tag.

**Output shape:**

```markdown
## Infra review — 9fin/<repo> #<num>

<author> · <base> ← <head> · CI: <pass/fail/pending> · touches: terraform/ , .github/workflows/

### Terraform modules / providers
- **module.<name>** → `9fin/<repo>//<path>` @ `<ref>` — ref exists ✅ / ❌
  - 🔴 passes `instance_type` but the module at `<ref>` has no such variable. Correct: `vm_size`, `disk_gb`.
    → source: https://github.com/9fin/<repo>/blob/<ref>/<path>/variables.tf

### GitHub Actions
- **uses: 9fin/<repo>/.github/actions/<name>@<ref>** — ref exists ✅ / ❌
  - 🟡 `with.region` not a declared input (action.yml expects `aws-region`).
    → source: https://github.com/9fin/<repo>/blob/<ref>/.github/actions/<name>/action.yml

### Other findings
- <state drift, hardcoded secret, missing env/prod counterpart, etc.>

### Verdict — <🟢 good to go / 🟡 merge with care / 🔴 hold>
<2–4 sentences on overall infra risk.>

**If not good to go — suggested resolution:**
- <rename `instance_type` → `vm_size` per variables.tf at <ref>; pin `@v2.3.1` (exists) instead of `@v2.4.0` (doesn't).>
```

**9fin Terraform notes:** TF lives per-repo under `terraform/` with `env/staging/` + `env/prod/` (`config.tfvars` + `config.remote`). Flag a change to one env without its counterpart. The `repos/` repo provisions other repos — its module sources point at internal module repos; resolve them the same way. If a ref can't be resolved (private repo the token can't read, deleted tag), say so — an unresolvable ref is itself a finding; don't guess the interface.

---

## Severity tags & shared output rules

Severity tags — default scale (use the repo file's scale and verdict vocabulary instead whenever it defines one; see Step 0):
- 🔴 **blocking** — must fix before merge (correctness bug, security hole, nonexistent ref, undeclared/missing required input, known regression/CVE that hits our usage).
- 🟡 **should-fix** — real issue, not strictly blocking (missing test, fragile edge case, stale-but-working action version).
- 🔵 **nit** — optional polish (naming, minor simplification).

Shared rules:
- Cite `file:line` (or `file`) so points are actionable/clickable; lines come from the diff hunks.
- Omit any severity section with no findings. Zero findings at all → say so: "No blocking or should-fix issues — looks mergeable." plus any nits.
- **Lead with CI if it's failing** — a failing check usually outranks code nits.
- Verdict (`🟢 good to go` / `🟡 merge with care` / `🔴 hold`): always pair a 🔴 with a concrete suggested resolution. State it plainly so Rain can act.
- Keep it under ~50–55 lines. For a huge PR, review the highest-risk files and say which you covered vs. skipped.
- Don't invent breaking changes / bugs you have no source for — absence of evidence is a finding, state it as such.
- Chat output, not a checked-in file — severity emojis are fine.
