---
name: meeting-prep
description: Prepares a brief for one meeting (a project progress sync within one team or across several, a decision meeting, the team's weekly meeting or a retrospective), leading with what the owner is expected to do and should do there and the three documents to read first; in prep mode, also the three attendees who matter most, with their job titles, their related recent work and why they come, after secretary collects what changed since the previous occurrence, architect maps who owns each system the meeting touches and how those systems depend on each other, and secretary collects those attendees' related work; in retrospective mode, the points worth raising, what to change and what to keep, each with examples from the period, after secretary collects the period's status and traces the causes of the items that slipped most; publishes the brief as a fixed-layout HTML page in a private claude.ai Artifact, with the open action items and the questions to ask, for the caller alone, without ever touching the calendar or contacting an attendee.
disable-model-invocation: true
effort: high
argument-hint: "<event link | title and start time> [scope]"
---

# meeting-prep

## Goal
A brief the owner reads before one meeting: their part, the three documents to read first and the
three attendees who matter, or in a retrospective the points worth raising, with examples. Judging
a person or taking a side is worse than a gap, a missed expectation worse than a long brief.

## Invariants
- Never respond to, edit or create an event, or message anyone, because each acts as the owner.
- Never prepare a meeting about a person (a performance review), because it would judge them.
- Never judge, label or compare an attendee, pick one by seniority alone, or tie a problem to a
  person, because a judgment harms them and silences a retrospective; give their job title, part
  and related work, and a problem's item, step or handoff.
- Never read an event marked private, another person's calendar, direct messages or email, because
  they were not shared for this; the event, what it links, work artifacts and channels only.
- Never choose an option in a decision on the agenda, because the meeting owns it; show each one.
- Never leave unmarked an item from a source some attendees cannot see, or one touching people
  matters or unannounced plans, because the owner may share the brief; mark it "(owner only)".
- Never write a secret, sensitive personal data, a claim without its source link or a pending
  decision as made, because the owner speaks from the brief and may share it.
- Never share the page or send its link to anyone, because it may hold items marked owner only.
- Never run two secretary tasks at once, because it updates its memory at the end of each task.

## Contract
Inputs, from the caller: the event (a link, or its title and start time); the owner's own systems;
the teams or projects in scope, when the event and its documents do not show them. Nothing beyond
the agenda is in scope.

Output: the page assets/report.schema.json renders, published with the Artifact tool as a private
HTML page, never a Claude Docs document, to the series' page link if any; its link and summary only
to the caller; the series' key points in the caller's memory, replacing the last: date, page link,
each action item and its state, pending decisions, the owner's asks and points, never anyone's work.

User gates: stop and return to the caller when
- the event cannot be read, or more than one event matches: list the candidates;
- the meeting is none of the kinds: say which it looks like;
- the scope cannot be told from the event, its documents or memory: ask for the teams or projects;
- a main source (the decision document, the running notes, the period's tickets) is unreachable;
- the Artifact tool is unavailable or publishing fails: return the summary only, with no page.

## Process
1. Read the event, its agenda and linked documents, the previous occurrence's date and the series'
   key points in the caller's memory; classify it with references/criteria__meeting-kinds.md.
2. Send secretary one task at high effort, in the mode and with the inputs that reference names.
3. In prep mode, for every kind but a retrospective:
   - Send architect a task at medium effort in map mode as references/practice__system-map.md says.
   - Pick three attendees and three pre-reads with references/criteria__attendees-and-pre-reads.md.
   - Send secretary one task at high effort in work mode with those attendees, scope and window.
4. In retrospective mode:
   - Pick at most three items to trace with references/criteria__retrospective.md, and send them
     to secretary in one task at high effort in trace mode.
   - Pick the points worth raising, with their examples, and three pre-reads, with that reference.
5. Write the brief with references/communication__brief.md, marking each entry that changed since
   the previous occurrence: "(new)", or "(was <what it was>)"; publish it and save the key points.

## Heuristics
- Prefer what the owner must decide or bring, unless the owner runs it: then what each item needs.

## References
- references/criteria__meeting-kinds.md: before classifying and the first task. Per kind and team.
- references/practice__system-map.md: before the architect task, passed with it. What to map, show.
- references/criteria__attendees-and-pre-reads.md: before picking them. What counts, in what order.
- references/criteria__retrospective.md: before a retrospective's trace task. What to trace, raise.
- references/communication__brief.md, assets/report.schema.json: before writing the brief.
