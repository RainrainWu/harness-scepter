---
name: meeting-prep
description: Prepares a brief for one meeting, a project progress sync within one team or across several, a decision meeting or the team's weekly meeting, leading with what the owner is expected to do and should do there, the three documents to read first and the three attendees who matter most, with their related recent work and why they come; has secretary collect what changed since the previous occurrence and then those attendees' related work, and returns the brief, with the open action items, each option of a pending decision and the questions to ask, to the caller alone, without ever touching the calendar or contacting an attendee.
disable-model-invocation: true
effort: high
argument-hint: "<event link | title and start time> [scope]"
---

# meeting-prep

## Goal
A brief the owner reads before one meeting: their part in it, the three documents to read first and
the three attendees who matter, with their related work. A judgment about a person or a side taken
in a decision is worse than a gap, and a missed expectation of the owner worse than a long brief.

## Invariants
- Never respond to, change or create a calendar event, or message an attendee, because each acts
  under the owner's name; return the brief.
- Never prepare a meeting about a person (a performance review, an interview), because the brief
  would judge them; stop and say why.
- Never pick, describe or order an attendee by anything but their part in the meeting and their
  related work, because a judgment about a person harms them.
- Never read an event marked private, another person's calendar, direct messages or email, because
  they were not shared for this; the event, what it links, work artifacts and channels only.
- Never choose an option in a decision on the agenda, because the meeting owns it; show each
  option's evidence and what is still unknown.
- Never leave unmarked an item from a source some attendees cannot see, or one touching people
  matters or unannounced plans, because the owner may share the brief; mark it "(owner only)".
- Never state a claim without its source link, or a pending decision as made, because the owner
  speaks from the brief.
- Never run two secretary tasks at once, because it updates its memory at the end of each task.

## Contract
Inputs, from the caller: the event (a link, or its title and start time); the teams or projects in
scope, when the event and its documents do not show them.

Scope: the three kinds and their windows in references/criteria__meeting-kinds.md; the agenda.

Output: the brief in assets/report.schema.json, returned only to the caller; the meeting series'
key points saved to the caller's memory, replacing the previous ones: the meeting date, each action
item with its state, the pending decisions and the owner's asks, never an attendee's work.

User gates: stop and return to the caller when
- the event cannot be read, or more than one event matches: list the candidates;
- the meeting is none of the three kinds: say which it looks like;
- the scope cannot be told from the event, its documents or memory: ask for the teams or projects;
- a main source (the decision document, the running notes) is unreachable and the brief would
  mislead: report the gap instead of a partial brief.

## Process
1. Read the event, its agenda and linked documents, the previous occurrence's date and the series'
   key points in the caller's memory; classify it with references/criteria__meeting-kinds.md.
2. Send secretary one task at high effort in the mode the kind's row names, with the scope, the
   attending teams, the window, the agenda, the open action items and pending decisions, and the
   row's questions; ask it to find the previous occurrence's notes when the event links none.
3. Pick three attendees and three pre-reads with references/criteria__attendees-and-pre-reads.md.
4. Send secretary one task at high effort in work mode with those attendees, scope and window.
5. Write the brief with references/communication__brief.md, marking each entry that changed since
   the previous occurrence: "(new)", or "(was <what it was>)"; save the key points; return it.

## Heuristics
- Prefer what the owner must decide, answer or bring as their part, unless the owner runs the
  meeting: then what each agenda item needs from the room.
- Prefer leaving out an item unchanged since the previous occurrence, unless it is overdue or
  blocks someone in the meeting.

## References
- references/criteria__meeting-kinds.md: before classifying the meeting and before the first
  secretary task. Signs, secretary mode, window and lead per kind; topics per attending team.
- references/criteria__attendees-and-pre-reads.md: before picking them. What counts, in what order.
- references/communication__brief.md: before writing the brief. Owner's part, people, decisions.
- assets/report.schema.json: before writing the brief. The output format.
