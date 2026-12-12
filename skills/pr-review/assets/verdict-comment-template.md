# pr-review verdict comment template

Dependency mode only. The fixed format of the verdict comment drafted for a version bump. This skill
only drafts it; whoever approves the pull request after the owner's explicit yes uses it as the
review body. Fill the angle-bracket parts and keep the emoji, headings and order.

Pick the heading by the outcome:

| Heading | When |
|---|---|
| ✅ Approve | Suggested verdict approve, and no decision needs a human call. |
| 💬 Worth discussing | Suggested verdict comment, or any item under "Decisions that need a human call". |
| ⛔ Request changes | At least one concern. |

```
## <heading emoji and text>

**<dependency>** `<current version>` → `<target version>`

<one sentence: why this outcome>

### 📋 Changelog
- <a change that matters>

### 💥 Breaking changes
- <a breaking change, and whether this code is affected>

### 🛡️ Security advisories
- <identifier>: <fixed or introduced>

### 🔍 Affected usages
- `<file>:<line>`: <the changed interface it uses>

### 🧪 Continuous integration
- Result: <passed, failed or pending>
- Coverage: <whether the checks exercise the changed code>
```

- One item per bullet, one line each. Write "- None" under a heading with nothing to report.
- Detail beyond that stays in the draft for the owner, never in this comment.
- Never name a person, an internal system or a deployment target in it; it is posted on the pull
  request.
