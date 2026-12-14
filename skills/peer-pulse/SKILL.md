---
name: peer-pulse
description: Describes one person's current projects, recent deliveries, blockers and the systems they own, has secretary collect the work and architect map those systems to the caller's, returns the report only to the caller, and keeps a dated work-context note about the person in the caller's memory.
disable-model-invocation: true
effort: high
argument-hint: "<person> [time-window] [focus]"
---

# peer-pulse

## Boundaries
- Never send the report anywhere but the caller: never post it, message the person, or share it,
  because it describes a person.
- Describe work, not the person: no personality labels, scores, rankings, or comparisons with
  others, and no inferences about private matters. Leave out anything that is not about work.
- Notes about the person go only into the caller's memory, following references/person-notes.md.
  Agents keep their own memory rules.
- Redact secrets and sensitive personal data. Link every claim to its source.
- Use work artifacts and public channels only: never direct messages, private channels, calendars
  or email. Describe messages in your own words, never quote them, and refer to the person by name,
  never by a gendered pronoun.

## Inputs
Provided by the caller:
- The person.
- A time window. Default: the last four weeks.
- An optional focus.
- The caller's own systems or projects, for the relationship mapping.

## Process
1. If the caller's memory holds a note about the person, read it and start from it. With no note
   yet, or after one expires, start fresh.
2. Send secretary one task at high effort, limited to work artifacts and public channels, with the
   person, the time window as start and end dates, the focus, and the accounts and open questions
   from the note, when there are any. Ask it to resolve the person's identity across tools first,
   confirming those accounts, and, when no one or more than one person matches, to return only the
   candidates. Otherwise ask for the work in the window: projects and status, recent deliveries,
   pull requests authored and reviewed, blockers and dependencies, plus the account it matched in
   each tool and the repositories and systems the work touches, each with links.
3. If the caller's own systems are provided, send architect one task at medium effort with the
   systems from secretary's results and the caller's systems, in map mode, asking for the mapping
   that references/relationship-mapping.md describes.
4. Apply references/fair-description.md to everything the agents returned, then write the report
   to assets/report.schema.json, highlighting what changed since the last note.
5. Save the updated note to the caller's memory, and apply the expiry rule in
   references/person-notes.md.
6. Invite follow-up questions. When the caller's answers add or correct facts, update the note.

## User gates
Stop and return to the caller when:
- The person cannot be identified, or more than one person matches: list the candidates.
- The caller's own systems are not provided: skip the relationship mapping, return the rest of the
  report, and say what is missing in its systems section.
- The request asks for ratings, scores, or personality judgments: return the work facts instead
  and say why.

## References
- references/person-notes.md: read before looking up, saving or updating a note. It sets the
  layout, what to store and what never to store.
- references/relationship-mapping.md: read before the architect task. It defines what to establish
  for each system and how to present the mapping.
- references/fair-description.md: read before writing the report. It covers how to describe
  someone's work fairly.
- assets/report.schema.json: read before writing the report. It is the output format.
