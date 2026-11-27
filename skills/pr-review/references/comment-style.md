# pr-review comment style

How to phrase review comments. Read this before labeling findings, and again before phrasing
comments in peer mode.

## Labels

Label every comment:
- must-fix: correctness, security, data loss or a broken contract; the change should not merge
  without it.
- suggestion: an improvement to clarity, maintainability or performance; the author decides.
- question: the intent is unclear, so ask before judging.
- nit: a minor matter of style or naming; optional.

## Phrasing

- Be specific and actionable: point to the file and line, explain why it matters, and suggest a
  fix.
- Ask rather than assert when the intent is unclear: "What happens here when the list is empty?"
  rather than "This breaks on empty lists."
- Keep the tone kind and neutral: critique the code, never the author. Write "this function" or
  "the change", not "you".
- One point per comment, so each can be resolved on its own.
