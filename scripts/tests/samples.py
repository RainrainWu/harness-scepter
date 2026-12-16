"""A valid repository in memory, and helpers to change one part of it, shared by the tests."""

from dataclasses import replace
from typing import Iterable, List

from harness.adapters.json_schema import JsonSchemaReader
from harness.adapters.markdown import MarkdownReader
from harness.entities.files import TextFile
from harness.entities.findings import Finding
from harness.entities.model import AgentFolder, BotFolder, DiagramFolder, RepositorySnapshot, SkillFolder
from harness.entities.policy import HOME_PLACEHOLDER
from harness.use_cases.check import parsed

SKILL_MD = """---
name: alpha
disable-model-invocation: true
effort: medium
---

# alpha

## Goal
A report the caller can act on.

## Invariants
- Never post anything, because the caller decides.

## Contract
Inputs: the link.

Output: the report.

User gates: stop when the link is missing.

## Process
1. Send worker one task at high effort with the input.
2. Write the report to assets/report.schema.json.

## Heuristics
- Prefer the newest source, unless it is unverified.

## References
- references/topic.md: read first.
- assets/report.schema.json: read before writing.
"""

REPORT_SPEC = ('{"$schema": "https://json-schema.org/draft/2020-12/schema", '
               '"title": "alpha report", "type": "object", "properties": {}}')

AGENT_MD = f"""---
name: worker
model: claude-opus-5-5
effort: high
memory: user
---

## Responsibilities
You are worker.
- Run: do the task and report.

## Invariants
- Never push, because the caller decides.

## Heuristics
- Prefer the newest source, unless it is unverified.

## Memories
All memory lives in {HOME_PLACEHOLDER}/agent-memory/worker/.

## Communication
Lead with the conclusion.

## References
- {HOME_PLACEHOLDER}/agents/worker/references/practice__notes.md: when needed.
- {HOME_PLACEHOLDER}/agents/worker/assets/run.schema.json: when returning.
"""

SOUL_MD = "# Umbrella\n\n## Scope\n## Peer\n## Initiative\n## Delivery\n## Iteration\n"

CLAUDE_MD = """## Roster
- Bots (created): Umbrella
- Skills (created): alpha
- Sub-agents (created): worker

## Settled decisions
"""


def valid_snapshot() -> RepositorySnapshot:
    skill = SkillFolder("alpha", TextFile("skills/alpha/SKILL.md", SKILL_MD),
                        {"topic.md": TextFile("skills/alpha/references/topic.md", "# topic\n")},
                        {"report.schema.json": TextFile("skills/alpha/assets/report.schema.json", REPORT_SPEC)})
    agent = AgentFolder("worker", TextFile("agents/worker/worker.md", AGENT_MD),
                        {"practice__notes.md": TextFile("agents/worker/references/practice__notes.md", "# notes\n")},
                        {"run.schema.json": TextFile("agents/worker/assets/run.schema.json",
                                                     REPORT_SPEC.replace("alpha report", "worker run"))})
    bot = BotFolder("umbrella", TextFile("bots/umbrella/SOUL.md", SOUL_MD), ("SOUL.md", "retro-log.md"))
    diagram = DiagramFolder("alpha", {"main": TextFile("docs/skills/alpha/main.json", '{"tag": "topic.md"}')}, ("main",))
    readme = TextFile("README.md", "skills/alpha/SKILL.md docs/skills/alpha/main.svg\n")
    return changed(RepositorySnapshot((skill,), (agent,), (bot,), {"alpha": diagram}, readme,
                                      TextFile("CLAUDE.md", CLAUDE_MD)))


def changed(snapshot: RepositorySnapshot, **changes: object) -> RepositorySnapshot:
    """The snapshot with these fields replaced, parsed again with the real readers, as the check use case does."""
    return parsed(replace(snapshot, **changes), MarkdownReader(), JsonSchemaReader())  # type: ignore[arg-type]


def with_skill_md(snapshot: RepositorySnapshot, text: str) -> RepositorySnapshot:
    return with_skill(snapshot, skill_md=TextFile("skills/alpha/SKILL.md", text))


def with_skill(snapshot: RepositorySnapshot, **changes: object) -> RepositorySnapshot:
    return changed(snapshot, skills=(replace(snapshot.skills[0], **changes),))  # type: ignore[arg-type]


def with_agent(snapshot: RepositorySnapshot, **changes: object) -> RepositorySnapshot:
    return changed(snapshot, agents=(replace(snapshot.agents[0], **changes),))  # type: ignore[arg-type]


def with_agent_md(snapshot: RepositorySnapshot, text: str) -> RepositorySnapshot:
    return with_agent(snapshot, definition=TextFile("agents/worker/worker.md", text))


def messages(findings: Iterable[Finding]) -> List[str]:
    return [finding.message for finding in findings]


def places(findings: Iterable[Finding]) -> List[tuple[str, int]]:
    return [(finding.path, finding.line) for finding in findings]


class StaticRepository:
    """A repository source that returns one snapshot."""

    def __init__(self, snapshot: RepositorySnapshot):
        self._snapshot = snapshot

    def snapshot(self) -> RepositorySnapshot:
        return self._snapshot
