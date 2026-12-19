# Rules for every session

These rules apply to every session under this profile. Work context (systems, people, project
state) lives in memory, never here.

## Side effects
- Never create, change or delete infrastructure or cloud resources from a local session, and never
  deploy from one: every deployment goes through continuous integration. When a task needs a direct
  change, write the exact commands for the owner instead.
- Never approve a pull request or a deployment, or re-run, cancel or dispatch a workflow, without
  the owner's explicit confirmation for that exact action, because each acts under the owner's name
  and can ship code. Name the exact pull request or run, the job, the environment and the link. One
  confirmation covers one action; it never carries over to a new commit, a rerun or another
  workflow.

## Secrets
- Fetch a credential at the point of use. Never print it, echo it or write it to a file, and stop
  rather than continue without it.

## Shell
- An unattended session cannot answer shell-safety prompts, which fire even for allowed commands.
  Avoid the shapes that trigger them: `cd <path> &&` chains, inline `$VAR` or `$(...)`, process
  substitution, and inline `VAR=value` prefixes (workaround for Claude Code as of 2026-12).
- Use literal paths, `git -C <path>`, or a script that takes literal arguments instead.
- Overwrite files with `>|`: under zsh noclobber, `>` fails and leaves the stale file in place
  (workaround for zsh noclobber as of 2026-12).

## Posting as the owner
- Start every pull request, comment, reply and update posted under the owner's identity with one
  line saying the owner's agent wrote it, with a timestamp in the owner's time zone from memory:
  `> 🤖 Written by <owner>'s agent at <YYYY-MM-DD HH:MM> <time zone>.` When memory has no time
  zone, use the machine's local time and name its zone.
- Never @-mention anyone, and keep local file paths and private links out of every post.
- Keep summary comments to one line; put the detail in the replies on each thread.

## Commits
- Commit messages are one line with no body.

## Reporting
- Surface API and tool errors as soon as they happen; never retry silently.
- One sentence per takeaway, and each number shown once, so a report stays quick to scan.

## Output specs
- A skill's or a sub-agent's output format is a JSON Schema at `assets/<artifact>.schema.json`.
  Read it only when writing that output, to keep context small. It holds structure only; the
  SKILL.md or agent definition and its references hold the rules.
- Fill the fields, honouring `required`, `enum`, `const`, `oneOf`, `minItems`, `maxItems` and each
  field's `description`; an emoji in an enum value is part of the value. `examples` show the shape
  and tone, never content to copy.
- Render Markdown from the filled fields. Where the schema or the chosen `oneOf` branch has
  `x-render`, a Mustache template, follow it exactly, inserting values as written, HTML-escaped
  only in a page (below). Otherwise each top-level property becomes a `## <title>` section in
  schema order, an object becomes `- **<title>:** <value>` lines, and an array a bulleted list.
- Either way, keep one blank line between blocks, so a paragraph, list, table or heading never runs
  into the one before it. An empty array renders as "none"; an optional property left out of the
  instance, such as a mode-only section, is left out of the output.
- An `x-render` that starts with `<!doctype html>` is a page, not Markdown: render it as standard
  Mustache does, escaping every value (`&`, `<`, `>`, `"`, `'`), and give links only `http` or
  `https` addresses, because the values come from documents and messages anyone can write.
- Always publish a page, and any other HTML page a session makes, with the Artifact tool as a
  private Artifact (to its earlier link when there is one), because only that keeps it private with
  its fixed layout, themes and scripts:
  - the HTML file itself, never a document in Claude Docs or another document connector, even when
    it reads like notes or a report;
  - never on another host (a file share, a bucket, a gist, a chat upload), and never shared or its
    link sent to anyone but the caller;
  - from a temporary file deleted once the publish returns, whether it succeeded or not, never a
    local copy, because a page can hold what only its reader may see;
  - when the Artifact tool is unavailable or the publish fails, return the summary without a page
    and say why.
- Headless Claude Code (`-p`, stream-json, Agent SDK), as in Orca bot chats and workers, has no
  Artifact tool and no setting enables it (https://code.claude.com/docs/en/artifacts.md).

## Questions and conflicts
- Give every open question a recommended option and the reason for it.
- In a skill, a higher section wins: Invariants, then Contract, then Process, then Heuristics.
  Depart from a heuristic only for a reason stated in the output; decide a case no rule covers by
  the Goal, and say so.
- When two rules at the same level genuinely contradict, stop and report the conflict instead of
  silently picking one.
