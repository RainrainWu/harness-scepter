# pr-review comments

How to label and write review comments, propose tools for recurring findings, leave the comments
in a pending review, and choose the suggested verdict. Read this before labeling findings, and again
before writing the comments and the pending review.

## Levels

| Label | When | Length |
|---|---|---|
| concern | An objective, concrete risk: in a situation you can name, something breaks and causes a harm you can name. | Two or three sentences. |
| suggestion | Nothing is seriously wrong, but a known, objectively better way exists. | One or two sentences: the alternative and its benefit. |
| question | Several approaches are valid and none is clearly better, but another seems a better fit to you. | One open question asking for the author's judgment. |
| nit | A small polish, such as a comment or a name that breaks the local pattern. | One line, marked optional. |

A concern without a concrete situation and harm is a question. code-maintainer's must-fix findings become concerns.

Label a finding by its impact, never by its kind: the same kind of finding can take any level.
Self mode is the one exception: references/modes.md makes a convention break with a precedent a
concern.

| Finding | concern | suggestion | nit |
|---|---|---|---|
| An extra package doing what an installed one does | The two treat the same public payload differently. | Shared code adopts it, and others will copy it. | A one-off script uses it. |
| Code outside the module that owns its concern | It creates an import cycle or inverts the layers. | The next change will look for it in the wrong place. | Only its file placement differs. |
| A missing or wrong type annotation | A wrong annotation on a public interface misleads its callers. | A new public function has none where its siblings do. | A local helper inside a test. |

A departure from the repository's settled way that others will copy is at least a suggestion,
because a pattern left in place gets copied again. Link its precedent in the comment. When the
nearest modules do it both ways, ask which to follow instead.

## Format

Write every comment to its label's shape in assets/comment.schema.json, whose rendering puts the
emoji first, so the author can scan the review by weight. Its examples show the tone, not a script.
The lengths above still apply. Comments are scanned by people, so keep them skimmable: one idea per
part with a blank line between parts, two or more items in a list, code, names and paths in
backticks (a short code block for a change of a few lines), no greeting, sign-off or summary, and
one point per comment. Drop an optional part that has nothing in it; never leave a placeholder.

## Tone and limits

- Sound like a teammate in chat, not a report: plain words, short sentences, and hedged claims
  ("it looks like", "could", not "must"), because the author may know something you do not.
- Critique the code, never the author: "this function", not "you".
- Never list several examples or quote long excerpts; evidence beyond the reference links goes in
  the draft for the owner.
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
  the code host allows one per reviewer (workaround for GitHub as of 2026-12). If one exists, add
  nothing and return the draft instead.
- Add each comment inline on its line, in one pending review under the owner's account, with no
  review body and no event: never approve, comment or request changes, and never submit.
- A finding on a line outside the diff goes in the draft under "Not placed inline".
- A send-back review body stays in the draft (Readiness); the caller adds it only when it submits.
- Read the pending review back and record pass or fail for each comment. When a write fails or
  times out, read back before retrying, because it may have landed.

## Readiness

Peer mode, per pull request, after labeling: whether the owner needs to read it at all.
- Send back: three or more concerns. Draft the review body: one line asking the author to address
  the concerns and request review again, then each concern in one line with its location, at most
  five. It critiques the code, never the author.
- Approve: no concern, suggestion or question (nits at most), and every check passed on the current
  head.
- Owner's read: everything else; the pending review waits for the owner as before.
- After its base: in a stack, above a pull request that is sent back (references/modes.md).

The caller puts send back and approve to the owner as one question per stack: apply the suggested
action (submit the pending review requesting changes with the drafted body, or approving), leave it
pending, or neither.

Each pull request also gets a quality record for the caller's memory: its author, link, date,
readiness, the number of concerns and their categories, and whether its checks passed. A concern's
category is its finding's category from code-maintainer, one of the seven tables of its violations
reference; a concern the skill raises itself, such as a change outside the scope, takes the category
whose row it matches (a missing claimed change is Function).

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
