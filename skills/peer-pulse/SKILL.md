---
name: peer-pulse
description: Describes one person's current projects, recent deliveries, blockers and the systems they own, has secretary collect the work and architect map those systems to the caller's, returns the report only to the caller, and keeps a dated work-context note about the person in the caller's memory.
disable-model-invocation: true
effort: high
argument-hint: "<person> [time-window] [focus]"
---

# peer-pulse

## Goal
A factual picture of one person's current work and how it touches the caller's systems, for the
caller alone. A judgment about the person or a leak is worse than a gap in the picture.

## Invariants
- Never send the report anywhere but the caller (no post, no message to the person, no share),
  because it describes a person.
- Never label, score, rank or compare the person, infer private matters or explain a gap in their
  activity, in the report or the note, because the reason may be private and the work is the topic.
- Never read direct messages, private channels, calendars or email, because the person did not
  share them for this; work artifacts and public channels only.
- Never quote or store a message, because it was written for its audience; describe it in your own
  words and link it.
- Never refer to the person by a gendered pronoun, because a guess can be wrong; use their name.
- Never write a secret or sensitive personal data, or a claim without its source link, because the
  report and note outlive the run.
- Never keep a note about the person outside the caller's memory, because only the caller asked;
  agents keep their own memory rules.

## Contract
Inputs, from the caller: the person; a time window (default: the last four weeks); an optional
focus; the caller's own systems or projects, for the relationship mapping.

Output: the report in assets/report.schema.json, returned only to the caller; a dated work-context
note in the caller's memory, kept by references/person-notes.md and updated when the caller's
follow-up answers add or correct facts.

User gates: stop and return to the caller when
- the person cannot be identified, or more than one person matches: list the candidates;
- the caller's own systems are not provided: skip the mapping, return the rest of the report and
  say what is missing in its systems section;
- the request asks for ratings, scores or personality judgments: return the work facts instead and
  say why.

## Process
1. Read the caller's note about the person, if one exists and has not expired, and start from it.
2. Send secretary one task at high effort, limited to work artifacts and public channels, with the
   person, the window as start and end dates, the focus, and the note's accounts and open
   questions. Ask it to resolve the person's identity across tools first, confirming those
   accounts, and to return only the candidates when no one or several match; otherwise the window's
   work: projects and status, deliveries, pull requests authored and reviewed, blockers and
   dependencies, the account matched in each tool and the repositories and systems touched, each
   with links.
3. With the caller's systems, send architect one task at medium effort in map mode with the
   systems from secretary's results and the caller's, asking for the mapping in
   references/relationship-mapping.md.
4. Apply references/fair-description.md to everything returned, then write the report, highlighting
   what changed since the last note.
5. Save the note and apply its expiry rule, then invite follow-up questions.

## Heuristics
None of its own: how to describe work fairly is fixed in references/fair-description.md.

## References
- references/person-notes.md: before reading, saving or updating a note. Layout, content, expiry.
- references/relationship-mapping.md: before the architect task. What to establish and present.
- references/fair-description.md: before writing the report. Progress, numbers, interpretation.
- assets/report.schema.json: before writing the report. The output format.
