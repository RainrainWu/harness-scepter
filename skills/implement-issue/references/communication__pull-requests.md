# implement-issue pull request text

How to write commit messages, pull request titles and descriptions, and questions for the owner.
Read this before the first round, for the implementation instance's commits, and again before
opening a pull request or asking the owner.

## Commit messages

- One line with no body: the change type, then what changed and why, referencing the ticket.
- The change type comes from the ticket's Type of Changes: feature → `feat`, fix → `fix`, docs →
  `docs`, style → `style`, refactor → `refactor`, test → `test`, build → `build`, others → `chore`.
- Where the repository's own conventions are stricter, follow them.

## Pull requests

- The title follows assets/pr-title.schema.json, such as
  `feat(ENG-142): Add Retries to the Export Upload`. Keep the ticket title's words and change only
  their case: capitalize every word except articles, conjunctions and prepositions of up to three
  letters (a, an, the, and, but, or, nor, as, at, by, for, in, of, on, per, to, via), which stay
  lowercase unless they come first or last.
- The description follows assets/pr-body.schema.json, including the ticket link; that link is the
  only connection the ticket needs. It holds the disclosure line, then exactly its two sections and
  nothing else: context that does not fit belongs in the commit messages or the review threads.

## Questions for the owner

- Ask each question as one line of context, the question, the options with the recommended one
  first, and links to the pull request, thread or check.
- Ask only what the ticket, the design spec and the repository cannot answer.
