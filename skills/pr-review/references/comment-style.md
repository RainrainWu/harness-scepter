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

Say as much as the label needs, no more. The evidence behind a finding goes in the draft for the
owner, never in the comment.

| Label | Length | Shape |
|---|---|---|
| must-fix | two or three sentences | What breaks, one concrete case, and the fix. Link one piece of evidence at most. |
| suggestion | one or two sentences | The alternative and its benefit, or a question. |
| question | one sentence | Why this and not that. |
| nit | one short line | Only when it matters at all; otherwise drop it. |

- Default to a question when the code might be intentional: "Why a list here rather than a set?"
  The author often has a reason; a question invites it, where a case built on evidence puts them on
  the defensive.
- Never list several examples, quote long excerpts, or explain at length to prove a minor point.
- Point to the file and line, and keep one point per comment, so each can be resolved on its own.
- Keep the tone kind and neutral: critique the code, never the author. Write "this function" or
  "the change", not "you".
- Keep the review light: at most five comments that are not must-fix, the ones that matter most.
  Report how many minor findings were dropped, without listing them.
