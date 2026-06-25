# Type 1 — General Code Change

Review in this priority order:

1. **Correctness bugs** — logic errors, off-by-one, wrong conditionals, unhandled `None`/null, shared-state mutation, async/await misuse, resource leaks (unclosed clients/connections), incorrect error handling, race conditions. Highest-value output.
2. **Security & data safety** — injection (SQL/ES/shell), secrets committed, missing authz checks, unsafe deserialization, PII in logs, overly broad IAM/Terraform permissions.
3. **Tests** — tests for new behaviour? Edge cases covered? Flag untested risky paths; don't demand tests for trivial changes.
4. **Repo-fit** — matches this repo's patterns (Step 0)? Flag convention breaks, not linter-owned style.
5. **Simplification / reuse** — duplicated logic, an existing helper that already does this, dead code, needless complexity.

Skip pure formatting/style the linter owns. Signal over volume. If unsure something is a bug, say so ("possible — depends on whether `x` can be empty") rather than asserting it.

## Output shape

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

### Verdict — <🟢 good to go / 🟡 merge with care / 🔴 hold>
```
