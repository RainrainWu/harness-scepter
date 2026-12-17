---
name: meeting-prep
description: Prepares a brief for one meeting, a project progress sync within one team or across several, a decision meeting or the team's weekly meeting, by reading the event and the documents it links, having secretary collect what changed since the previous occurrence and what each attending team owes or waits on, and returning what the owner must decide, answer or bring, the open action items, each option of a pending decision with its evidence, and the questions to ask, to the caller alone, without ever touching the calendar or contacting an attendee.
disable-model-invocation: true
effort: high
argument-hint: "<event link | title and start time> [scope]"
---

# meeting-prep

## Goal
A brief the owner reads in the minutes before one meeting: what it needs from them, what changed
since last time, and what to ask. A claim without a source or a side taken in a decision is worse
than a gap, and a missed ask or overdue action item worse than a long brief.

## Invariants
- Never respond to, change or create a calendar event, or message an attendee, because each acts
  under the owner's name; return the brief.
- Never prepare a meeting about a person (a performance review, an interview), because the brief
  would judge them; stop and say why.
- Never describe an attendee beyond their part in an agenda item, because a judgment about a person
  harms them.
- Never read an event marked private, another person's calendar, direct messages or email, because
  they were not shared for this; the event, what it links, work artifacts and channels only.
- Never choose an option in a decision on the agenda, because the meeting owns it; show each
  option's evidence and what is still unknown.
- Never leave unmarked an item from a source some attendees cannot see, or one touching people
  matters or unannounced plans, because the owner may share the brief; mark it "(owner only)".
- Never state a claim without its source link, or a pending decision as made, because the owner
  speaks from the brief.
- Never send secretary more than one task per run, because it updates its memory at the end of each
  task.

## Contract
Inputs, from the caller: the event (a link, or its title and start time); the teams or projects in
scope, when the event and its documents do not show them.

Scope: the three kinds in references/criteria__meeting-kinds.md; work since the previous occurrence
(for a first one, the window its row sets); nothing outside the agenda and the scope.

Output: the brief in assets/report.schema.json, returned only to the caller; the meeting series'
key points saved to the caller's memory, replacing the previous ones: the meeting date, each action
item with its state, the pending decisions and the owner's asks.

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
3. Write the brief with references/communication__brief.md, in the agenda's order, marking each
   entry that changed since the previous occurrence: "(new)", or "(was <what it was>)".
4. Save the key points, then return the brief.

## Heuristics
- Prefer what the owner must decide, answer or bring over background, unless the owner runs the
  meeting: then lead with the agenda and what each item needs from the room.
- Prefer leaving out an item unchanged since the previous occurrence, unless it is overdue or
  blocks someone in the meeting.

## References
- references/criteria__meeting-kinds.md: before classifying the meeting and before the secretary
  task. Signs, secretary mode, window and lead per kind; topics per attending team.
- references/communication__brief.md: before writing the brief. Order, depth, decisions, people.
- assets/report.schema.json: before writing the brief. The output format.
