# Type 3 — Infra Change (Terraform / GitHub Actions)

The real risk is **whether module sources and action references are correct, pinned to a ref that exists, and called with inputs the source actually accepts**. Resolve each reference against its real source in the `9fin` org.

**Step A — Inventory.** From `get_diff`/`get_files`, list every external reference:
- **Terraform** — `module "<name>" { source = "..." }` with `?ref=<ver>`. Separate 9fin-internal (`git::https://github.com/9fin/...`) from public registry (`hashicorp/aws`, `terraform-aws-modules/...`). Note `required_providers` version changes.
- **GitHub Actions** — `uses:` lines. Separate 9fin-internal (`9fin/<repo>/.github/actions/<name>@<ref>`) from third-party (`actions/checkout@v4`).

**Step B — Resolve 9fin-internal references** (`owner: "9fin"`):
1. **Validate the ref** — `list_tags`/`get_tag`/`list_releases`. Nonexistent ref → 🔴.
2. **Fetch the interface at that ref** — `get_file_contents` with `ref: "refs/tags/<tag>"`: TF → `variables.tf` + `outputs.tf`; GHA → `action.yml` inputs or reusable workflow's `on.workflow_call.inputs`.
3. **Compare to how the PR calls it** — every passed arg is a declared variable; required variables supplied; no removed-at-this-ref variables/outputs. GHA: every `with:` key declared; required inputs present.

For **public** modules/actions, sanity-check the version pin exists (`WebSearch`); deep-dive only on unusual inputs.

**Step C — Source URLs** (mandatory for anything used incorrectly):
- TF 9fin module → `https://github.com/9fin/<repo>/blob/<ref>/<path>/variables.tf`
- GHA 9fin action → `https://github.com/9fin/<repo>/blob/<ref>/.github/actions/<name>/action.yml`
- Public → Terraform Registry or action repo at the tag.

**9fin Terraform notes:** TF lives under `terraform/` with `env/staging/` + `env/prod/`. Flag a change to one env without its counterpart. Unresolvable ref (private repo, deleted tag) → finding; don't guess the interface.

## Output shape

```markdown
## Infra review — 9fin/<repo> #<num>
<author> · <base> ← <head> · CI: <pass/fail/pending> · touches: terraform/, .github/workflows/

### Terraform modules / providers
- **module.<name>** → `9fin/<repo>//<path>` @ `<ref>` — ref exists ✅/❌
  - 🔴 passes `instance_type` but module at `<ref>` has no such variable. Correct: `vm_size`.
    → source: https://github.com/9fin/<repo>/blob/<ref>/<path>/variables.tf

### GitHub Actions
- **uses: 9fin/<repo>/.github/actions/<name>@<ref>** — ref exists ✅/❌
  - 🟡 `with.region` not a declared input (action.yml expects `aws-region`).
    → source: https://github.com/9fin/<repo>/blob/<ref>/.github/actions/<name>/action.yml

### Other findings
- <state drift, hardcoded secret, missing env/prod counterpart, etc.>

### Verdict — <🟢 good to go / 🟡 merge with care / 🔴 hold>
<2–4 sentences on overall infra risk.>
```
