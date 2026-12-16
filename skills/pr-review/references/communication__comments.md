# pr-review comment writing

How to write review comments. Read this before writing them.

## Format

Write every comment to its label's shape in assets/comment.schema.json, whose rendering puts the
emoji first, so the author can scan the review by weight. Its examples show the tone, not a script.
The lengths in references/criteria__comments.md still apply. Comments are scanned by people, so
keep them skimmable: one idea per part with a blank line between parts, two or more items in a
list, code, names and paths in backticks (a short code block for a change of a few lines), no
greeting, sign-off or summary, and one point per comment. Drop an optional part that has nothing in
it; never leave a placeholder.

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
