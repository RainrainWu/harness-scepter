# Type 2 — Dependency Bump (Renovate / Dependabot)

Lockfile churn is mechanical; what matters is **blast radius in our code** and **known problems with the new version**.

**Step A — Version deltas.** List every changed package: `from → to`, jump kind (patch / minor / major), direct vs transitive. Terraform provider/module version pins count as bumps too.

**Step B — Usage impact.** Find how heavily we use each bumped package.
- Local repo → `Grep`/`Glob`. Otherwise → `search_code` + `get_file_contents`.
- Summarise: *"Used in N files; we call `<api>`"* or *"No direct usage — transitive via `<parent>`."*

**Step C — Known issues.** Use `WebSearch` then `WebFetch`, in order:
1. Official changelog/release notes for the `to` version — look for BREAKING CHANGES / migration sections.
2. Fresh GitHub issues against the `to` version.
3. Security advisories — a bump fixing a CVE is a reason to merge; one introducing a vuln is blocking.
Cross-reference: only issues touching the APIs we actually use matter. State "no notable issues surfaced for `<to>`" explicitly if clean.

**Single vs multiple packages.** A package pinned in several files is still one package — fold its pins, note "pinned in N files". Multiple packages → render a Bumps table + per-package subsections. Apply the same multi-package layout to the GitHub conclusion comment.

## Output shape — single package

```markdown
## Dependency review — 9fin/<repo> #<num>
Renovate · <base> ← <head> · CI: <pass/fail/pending>

### Bumps
- **<pkg>** `<from>` → `<to>` (**minor/major/patch**, direct/transitive)

### Usage impact
- **<pkg>** — used in <N> files; we call `<api>`.
  - `path/to/file.py:42` — <how it's used>

### Known issues
- 🔴/🟡/🔵 <finding> — <source link>. Affects us? <yes/no — why>
- _No notable issues surfaced for `<to>`._

### Verdict — <🟢 good to go / 🟡 merge with care / 🔴 hold>
<2–4 sentences: overall risk and merge safety.>
```

## Output shape — multiple packages

```markdown
## Dependency review — 9fin/<repo> #<num>
Renovate · <base> ← <head> · CI: <pass/fail/pending> · <N> packages bumped

### Bumps
| Package | Type | Jump | Change | Pinned in |
|---|---|---|---|---|
| `<pkg-a>` | lib | patch | `<from>` → `<to>` | 2 files |

### `<pkg-a>` — usage & known issues
- **Usage:** used in <N> files; we call `<api>`.
- 🔴/🟡/🔵 <finding> — <source link>. Affects us? <yes/no>
- _No notable issues surfaced for `<to>`._

### Verdict — <🟢 good to go / 🟡 merge with care / 🔴 hold>
<2–4 sentences. Call out which package drives the verdict.>
```
