# pr-review comments

How to label and write review comments, propose tools for recurring findings, leave the comments
in a pending review, and choose the suggested verdict. Read this before labeling findings, and again
before writing the comments and the pending review.

## Levels

| Label | When | Length | Reference links |
|---|---|---|---|
| concern | An objective, concrete risk: in a situation you can name, something breaks and causes a harm you can name. | Two or three sentences. | Up to two, as a list. |
| suggestion | Nothing is seriously wrong, but a known, objectively better way exists. | One or two sentences: the alternative and its benefit. | Up to one. |
| question | Several approaches are valid and none is clearly better, but another seems a better fit to you. | One open question asking for the author's judgment. | None. |
| nit | A small polish, such as a comment or a name that breaks the local pattern. | One line, marked optional. | None. |

When a finding fits two labels, use the lower one. A concern without a concrete situation and harm
is a question. code-maintainer's must-fix findings become concerns.

## Format

Write every comment to its label's shape in assets/comment.schema.json, whose rendering puts the
emoji first, so the author can scan the review by weight. Its examples show the tone, not a script.
The lengths and link limits above still apply. Comments are read by people:
- One idea per part, with a blank line between parts.
- Two or more items, such as reasons, cases or links, go in a list, never in one sentence.
- Code, names and paths in backticks; a short code block for a proposed change of a few lines.
- Drop an optional part that has nothing in it; never leave a placeholder.
- No greeting, sign-off or summary: one point per comment.

## Tone and limits

- Keep an open mind: describe what you see and ask, because the author may know something you do
  not. Prefer "it looks like", "could" and "would it help" to "this is wrong", "must" and "always".
- Write the way a teammate talks in a chat: plain everyday words, short sentences, contractions.
  No formal or stiff phrasing ("it should be noted", "consider leveraging", "in order to"), no
  jargon where a plain word works. Slightly loose grammar is fine; sounding natural matters more.
- Critique the code, never the author: "this function", not "you".
- One point per comment, anchored to its file and line. Never list several examples or quote long
  excerpts; evidence beyond the reference links goes in the draft for the owner.
- Comment on the change itself. Findings about the description's wording, the rollout timing or
  the ticket's scope go in the draft for the owner, never in a comment.
- At most five comments that are not concerns, the ones that matter most. Report how many minor
  findings were dropped, without listing them.

## Recurring findings

When code-maintainer marks a finding as recurring in this repository, a comment is the most
expensive fix: it catches the problem once, after the fact. In the field for the owner, add one line
proposing the lint rule, type or test that would catch it before review. Keep the posted comment at
its level's length, and never mention the proposal in it.

## Pending review

Peer mode only. The owner reads the pending review and submits it; this skill never does.
- Before creating one, check whether the owner already has a pending review on the pull request:
  the code host allows one per reviewer. If one exists, add nothing and return the draft instead.
- Add each comment inline on its line, in one pending review under the owner's account, with no
  review body and no event: never approve, comment or request changes, and never submit.
- A finding on a line outside the diff goes in the draft under "Not placed inline".
- Read the pending review back and record pass or fail for each comment. When a write fails or
  times out, read back before retrying, because it may have landed.

## Suggested verdict

- Request changes when there is at least one concern.
- Comment when there are suggestions or questions but no concern.
- Approve when there is nothing, or only nits.
- In self mode, approve means ready to ask for reviewers.
- In dependency mode, also recommend whether to approve and merge, for the owner to decide: yes only
  when the verdict is approve and no decision needs a human call. Draft the verdict comment to
  assets/verdict-comment.schema.json; it is posted only as the body of an approval the owner said
  yes to, never by this skill. One line per item; detail stays in the draft. Never name a person,
  an internal system or a deployment target in it.
