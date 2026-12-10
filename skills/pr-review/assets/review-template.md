# pr-review review template

Fill every section in this order. Write "none" when a section has nothing to report.
When the diff exposes a secret, put "URGENT: secret exposed" on the first line, name the file, the
line and the kind of secret but never its value, say that it needs rotating, and stop there.

## Summary
- Mode: <self, peer or dependency>
- Suggested verdict: <approve, comment or request changes>
- <what the change does and the main findings, in three lines or fewer>

## Comments
Ordered must-fix, suggestion, question, nit.

- <file>:<line>
  - Comment: <the comment, in its label's block in assets/comment-template.md>
  - For the owner, not posted: <the evidence behind it, where useful>
  - Could a tool catch this?: <for a recurring finding, the lint rule, type or test; otherwise omit>

Minor findings dropped: <count>
Not placed inline: <findings on lines outside the diff, or "none">
Pending review: <link and pass or fail per comment; or "not created" and why>

## Existing threads taken into account
- <thread link>: <what it raises, and how this review treated it>

## Continuous integration status
- <check>: <passed, failed or pending>; <link>

## Version change analysis
Dependency mode only.
- Version: <current> → <target>
- Changelog: <the changes that matter>
- Breaking changes: <list>
- Security advisories: <list>
- Affected usages: <file and line for each use of a changed interface>
- Approve and merge: <recommended yes or no>, because <one line>. The owner decides; this skill
  never approves or merges.
- Verdict comment, the review body if the owner says yes:
  <the comment, filled in from assets/verdict-comment-template.md>

## Decisions that need a human call
- <decision, why it needs a human call, and the options>

## Edits, limitations and data gaps
- Edits made by agents: <should be none; list any>
- Limitations: <such as a review from the diff only>
- Data gaps: <sources that were unreachable or incomplete>
