"""A valid repository in memory, and helpers to change one part of it, shared by the tests."""

from collections.abc import Iterable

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
- references/practice__topic.md: read first.
- assets/report.schema.json: read before writing.
"""

REPORT_SPEC = (
    '{"$schema": "https://json-schema.org/draft/2020-12/schema", '
    '"title": "alpha report", "type": "object", "properties": {}}'
)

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
    skill = SkillFolder(
        name="alpha",
        skill_md=TextFile(path="skills/alpha/SKILL.md", text=SKILL_MD),
        references={
            "practice__topic.md": TextFile(path="skills/alpha/references/practice__topic.md", text="# topic\n")
        },
        assets={"report.schema.json": TextFile(path="skills/alpha/assets/report.schema.json", text=REPORT_SPEC)},
    )
    agent = AgentFolder(
        name="worker",
        definition=TextFile(path="agents/worker/worker.md", text=AGENT_MD),
        references={
            "practice__notes.md": TextFile(path="agents/worker/references/practice__notes.md", text="# notes\n")
        },
        assets={
            "run.schema.json": TextFile(
                path="agents/worker/assets/run.schema.json", text=REPORT_SPEC.replace("alpha report", "worker run")
            )
        },
    )
    bot = BotFolder(
        name="umbrella",
        soul=TextFile(path="bots/umbrella/SOUL.md", text=SOUL_MD),
        file_names=("SOUL.md", "retro-log.md"),
    )
    diagram = DiagramFolder(
        skill="alpha",
        exports=("main",),
        sources={"main": TextFile(path="docs/skills/alpha/main.json", text='{"tag": "practice__topic.md"}')},
    )
    readme = TextFile(path="README.md", text="skills/alpha/SKILL.md docs/skills/alpha/main.svg\n")
    return changed(
        RepositorySnapshot(
            skills=(skill,),
            agents=(agent,),
            bots=(bot,),
            diagrams={"alpha": diagram},
            readme=readme,
            claude_md=TextFile(path="CLAUDE.md", text=CLAUDE_MD),
        )
    )


def changed(snapshot: RepositorySnapshot, **changes: object) -> RepositorySnapshot:
    """The snapshot with these fields replaced, parsed again with the real readers, as the check use case does."""
    return parsed(snapshot.replace(**changes), MarkdownReader(), JsonSchemaReader())


def with_skill_md(snapshot: RepositorySnapshot, text: str) -> RepositorySnapshot:
    return with_skill(snapshot, skill_md=TextFile(path="skills/alpha/SKILL.md", text=text))


def with_skill(snapshot: RepositorySnapshot, **changes: object) -> RepositorySnapshot:
    return changed(snapshot, skills=(snapshot.skills[0].replace(**changes),))


def with_agent(snapshot: RepositorySnapshot, **changes: object) -> RepositorySnapshot:
    return changed(snapshot, agents=(snapshot.agents[0].replace(**changes),))


def with_agent_md(snapshot: RepositorySnapshot, text: str) -> RepositorySnapshot:
    return with_agent(snapshot, definition=TextFile(path="agents/worker/worker.md", text=text))


def messages(findings: Iterable[Finding]) -> list[str]:
    return [finding.message for finding in findings]


def places(findings: Iterable[Finding]) -> list[tuple[str, int]]:
    return [(finding.path, finding.line) for finding in findings]


class StaticRepository:
    """A repository source that returns one snapshot."""

    def __init__(self, snapshot: RepositorySnapshot):
        self._snapshot = snapshot

    def snapshot(self) -> RepositorySnapshot:
        return self._snapshot
