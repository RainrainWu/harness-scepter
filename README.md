# scepter

Portable behavior for Claude Code work sessions, in three layers. Work content (tech stack, systems,
project state, people) never lives here; it stays in the work profile's memory.

| Layer | Decides | Lives in |
|---|---|---|
| **Bots** | When and what to run: triggers, event filtering, judgment, routing, escalation to the owner | `bots/<bot-name>/SOUL.md` |
| **Skills** | The task contract: inputs, steps, output; each runs only on a bot message starting with `/<skill-name>` | `skills/<skill-name>/SKILL.md` |
| **Sub-agents** | Domain knowledge and their own rules of work; they never know their caller | `agents/<agent-name>/<agent-name>.md` |

## Architecture

<img src="docs/architecture-dark.svg" alt="Umbrella, Breeze and Shizuku run on the Orca host, build their SOUL.md from one local clone of this repo that Umbrella syncs daily, and send /skill-name messages to their engineering, business and research skills. Breeze sends Umbrella the priority brief and Shizuku sends it proposals; Umbrella escalates to the owner. Skills delegate to five sub-agents under ~/.claude-work, whose memory stays outside the repo; Umbrella runs scripts/install.py on each sync, which creates the ~/.claude-work symlinks and renders the agents. A CI check runs scripts/check.py on every pull request to this repo, which the owner reviews." width="100%">

- **Install:** `uv run scripts/install.py` symlinks `profile/CLAUDE.md` and `skills` into
  `~/.claude-work` and renders each agent definition there with this machine's home folder, linking
  its references and assets back to the repo.
  - Re-run it after pulling a change to an agent definition.
  - It replaces only the agents it installed, so other agents in `~/.claude-work/agents` stay.
  - When it would overwrite anything else, it installs nothing.
- **Run:** start bot sessions with `CLAUDE_CONFIG_DIR=~/.claude-work`.
- **Sync:** Umbrella syncs one local clone daily (fast-forward, `scripts/install.py`, agent memory
  refresh); each bot then rebuilds its `SOUL.md` with `bots/_shared/collaboration.md` from that
  clone and refreshes its own memory, so all three run one commit.

The diagram was generated with [Archify](https://github.com/tt-a1i/archify) from the repository
contents at commit `4652050`.

## Skills

Each skill's flow, one diagram per mode. Expand a skill to see it; how to read and regenerate the
diagrams is in [docs/skills/README.md](docs/skills/README.md).

### Umbrella

<details>
<summary><b><code>/plan-issue</code></b> — Design spec and dependency-linked sub-tickets for a parent ticket (<a href="skills/plan-issue/SKILL.md">SKILL.md</a>)</summary>

<img src="docs/skills/plan-issue/plan.svg" alt="plan-issue plan flow" width="100%">

</details>

<details>
<summary><b><code>/implement-issue</code></b> — Implement-and-review loop that opens or updates pull requests, never drafts, only once a full local review of the whole stack finds nothing, then labels them for the AI review, re-adds the label after each push for a new review, and fixes failing checks and AI review comments until both are clean (<a href="skills/implement-issue/SKILL.md">SKILL.md</a>)</summary>

<img src="docs/skills/implement-issue/implement.svg" alt="implement-issue implement flow" width="100%">

</details>

<details>
<summary><b><code>/pr-review</code></b> — Review draft for a pull request in self, peer or dependency mode (<a href="skills/pr-review/SKILL.md">SKILL.md</a>)</summary>

<img src="docs/skills/pr-review/review.svg" alt="pr-review review flow" width="100%">

</details>

<details>
<summary><b><code>/diagnose-anomaly</code></b> — Root cause and fix plan for an alert, without touching running systems (<a href="skills/diagnose-anomaly/SKILL.md">SKILL.md</a>)</summary>

<img src="docs/skills/diagnose-anomaly/diagnose.svg" alt="diagnose-anomaly diagnose flow" width="100%">

</details>

<details>
<summary><b><code>/refine-rfc</code></b> — Drafts a technical proposal or a comparison of alternatives, revises an RFC, or reviews a design document (<a href="skills/refine-rfc/SKILL.md">SKILL.md</a>)</summary>

<b>draft: proposal</b>

<img src="docs/skills/refine-rfc/draft.svg" alt="refine-rfc draft proposal flow" width="100%">

<b>draft: comparison</b>

<img src="docs/skills/refine-rfc/comparison.svg" alt="refine-rfc draft comparison flow" width="100%">

<b>revise</b>

<img src="docs/skills/refine-rfc/revise.svg" alt="refine-rfc revise flow" width="100%">

<b>review</b>

<img src="docs/skills/refine-rfc/review.svg" alt="refine-rfc review flow" width="100%">

</details>

<details>
<summary><b><code>/codebase-atlas</code></b> — Weekly fathom atlas of a Python repository's default branch, rated from your checkout without touching it and kept locally: a risk heat map, a page per folder and a card per module, read by design and review (<a href="skills/codebase-atlas/SKILL.md">SKILL.md</a>)</summary>

<img src="docs/skills/codebase-atlas/refresh.svg" alt="codebase-atlas refresh flow" width="100%">

</details>

### Breeze

<details>
<summary><b><code>/decision-brief</code></b> — Keeps the priority brief current from roadmap and business changes (<a href="skills/decision-brief/SKILL.md">SKILL.md</a>)</summary>

<b>refresh</b>

<img src="docs/skills/decision-brief/refresh.svg" alt="decision-brief refresh flow" width="100%">

<b>event</b>

<img src="docs/skills/decision-brief/event.svg" alt="decision-brief event flow" width="100%">

</details>

<details>
<summary><b><code>/wrap-up-cycle</code></b> — Update draft for a cycle, marking what changed (<a href="skills/wrap-up-cycle/SKILL.md">SKILL.md</a>)</summary>

<img src="docs/skills/wrap-up-cycle/wrap-up.svg" alt="wrap-up-cycle wrap-up flow" width="100%">

</details>

<details>
<summary><b><code>/peer-pulse</code></b> — A private Artifact page with a person's recent work, activity, capability scores against fixed bars and how their systems meet yours (<a href="skills/peer-pulse/SKILL.md">SKILL.md</a>)</summary>

<img src="docs/skills/peer-pulse/pulse.svg" alt="peer-pulse pulse flow" width="100%">

</details>

<details>
<summary><b><code>/meeting-prep</code></b> — On request, a private Artifact page to read before a project progress sync (one team or several), a decision meeting or the team weekly: your part in it, the three documents to read first and the three attendees who matter, with their job titles and related work, and who owns which system; before a retrospective, the points worth raising, what to change and what to keep, each with examples from the period (<a href="skills/meeting-prep/SKILL.md">SKILL.md</a>)</summary>

<b>prep</b>

<img src="docs/skills/meeting-prep/prep.svg" alt="meeting-prep prep flow" width="100%">

<b>retrospective</b>

<img src="docs/skills/meeting-prep/retrospective.svg" alt="meeting-prep retrospective flow" width="100%">

</details>

### Shizuku

<details>
<summary><b><code>/tool-watch</code></b> — News, alternative trends, replacement and upgrade sizing for core tools (<a href="skills/tool-watch/SKILL.md">SKILL.md</a>)</summary>

<b>scan</b>

<img src="docs/skills/tool-watch/scan.svg" alt="tool-watch scan flow" width="100%">

<b>trends</b>

<img src="docs/skills/tool-watch/trends.svg" alt="tool-watch trends flow" width="100%">

<b>replace</b>

<img src="docs/skills/tool-watch/replace.svg" alt="tool-watch replace flow" width="100%">

<b>size</b>

<img src="docs/skills/tool-watch/size.svg" alt="tool-watch size flow" width="100%">

</details>

<details>
<summary><b><code>/tech-discovery</code></b> — Paper suggestions, topic scans and single-item evaluations (<a href="skills/tech-discovery/SKILL.md">SKILL.md</a>)</summary>

<b>papers</b>

<img src="docs/skills/tech-discovery/papers.svg" alt="tech-discovery papers flow" width="100%">

<b>scan</b>

<img src="docs/skills/tech-discovery/scan.svg" alt="tech-discovery scan flow" width="100%">

<b>evaluate</b>

<img src="docs/skills/tech-discovery/evaluate.svg" alt="tech-discovery evaluate flow" width="100%">

</details>

### Every bot

<details>
<summary><b><code>/retro</code></b> — A bot's weekly or joint retrospective, with one to three proposals (<a href="skills/retro/SKILL.md">SKILL.md</a>)</summary>

<img src="docs/skills/retro/retro.svg" alt="retro retro flow" width="100%">

</details>
