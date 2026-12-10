# pr-review verdict comment template

Dependency mode only. The fixed format of the verdict comment drafted for a version bump. This skill
only drafts it; whoever approves the pull request after the owner's explicit yes uses it as the
review body. Fill the angle-bracket parts and keep the emoji, headings and row order.

Pick the heading by the outcome:

| Heading | When |
|---|---|
| ✅ Safe to merge | Suggested verdict approve, and no decision needs a human call. |
| ⚠️ Needs a human call | Any item under "Decisions that need a human call". |
| ⛔ Not safe to merge | At least one must-fix. |

```
## <heading emoji and text>

**<dependency>** <current version> → <target version>

| | |
|---|---|
| 📋 Changelog | <the changes that matter, one line; "nothing relevant" when so> |
| 💥 Breaking changes | <list, or "none"> |
| 🛡️ Security advisories | <fixed or introduced, with identifiers; or "none"> |
| 🔍 Affected usages | <count, with the files; or "none"> |
| 🧪 Continuous integration | <passed, failed or pending>; <whether the checks exercise the changed code> |

<one sentence: why this outcome>
```

- One line per row. Detail stays in the draft for the owner, never in this comment.
- Never name a person, an internal system or a deployment target in it; it is posted on the pull
  request.
