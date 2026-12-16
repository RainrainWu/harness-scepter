"""A read-only snapshot of the parts of harness-scepter that the rules look at."""

from collections.abc import Iterator, Mapping

from pydantic import Field

from harness.entities.files import Document, FolderFiles, Spec, TextFile, text_files
from harness.entities.value import Value


class SkillFolder(Value):
    """skills/<name>/: its SKILL.md, and every file under references/ and assets/ by name."""

    name: str
    skill_md: TextFile | None
    references: FolderFiles = Field(default_factory=dict)
    assets: FolderFiles = Field(default_factory=dict)

    @property
    def path(self) -> str:
        return f"skills/{self.name}"


class AgentFolder(Value):
    """agents/<name>/: its definition, and every file under references/ and assets/ by name."""

    name: str
    definition: TextFile | None
    references: FolderFiles = Field(default_factory=dict)
    assets: FolderFiles = Field(default_factory=dict)

    @property
    def path(self) -> str:
        return f"agents/{self.name}"


class BotFolder(Value):
    """bots/<name>/: its SOUL.md and the names of every file in it."""

    name: str
    soul: TextFile | None
    file_names: tuple[str, ...] = ()

    @property
    def path(self) -> str:
        return f"bots/{self.name}"


class DiagramFolder(Value):
    """docs/skills/<skill>/: diagram sources by mode, and the modes with an exported SVG."""

    skill: str
    sources: dict[str, TextFile] = Field(default_factory=dict)
    exports: tuple[str, ...] = ()


class ChangeSet(Value):
    """The files changed since a base ref, or the error that stopped the comparison."""

    base: str
    changed_files: tuple[str, ...] = ()
    error: str | None = None


class DenyListNotConfigured(Value):
    """No deny list is set, so the work-content scan is skipped."""


class DenyListUnusable(Value):
    """A deny list is set or required, but cannot be used, and why."""

    reason: str


class DenyListTerms(Value):
    """Work-content terms read from outside the repository."""

    terms: tuple[str, ...]


DenyList = DenyListNotConfigured | DenyListUnusable | DenyListTerms


class RepositorySnapshot(Value):
    skills: tuple[SkillFolder, ...]
    agents: tuple[AgentFolder, ...]
    bots: tuple[BotFolder, ...]
    diagrams: dict[str, DiagramFolder]
    readme: TextFile
    claude_md: TextFile
    top_level_entries: tuple[str, ...] = ()
    tracked_text_files: tuple[TextFile, ...] = ()
    changes: ChangeSet | None = None
    deny_list: DenyList = DenyListNotConfigured()
    documents: Mapping[str, Document] = Field(default_factory=dict)
    specs: Mapping[str, Spec] = Field(default_factory=dict)

    def markdown_files(self) -> Iterator[TextFile]:
        """Every file the rules read as Markdown.

        That is each SKILL.md, agent definition and SOUL.md, the skills' and agents' references, and CLAUDE.md.
        """
        for skill in self.skills:
            yield from (
                (skill.skill_md, *text_files(skill.references)) if skill.skill_md else text_files(skill.references)
            )
        for agent in self.agents:
            yield from (
                (agent.definition, *text_files(agent.references)) if agent.definition else text_files(agent.references)
            )
        yield from (bot.soul for bot in self.bots if bot.soul)
        yield self.claude_md

    def spec_files(self) -> Iterator[TextFile]:
        """Every output spec under a skill's or an agent's assets/."""
        for assets in [skill.assets for skill in self.skills] + [agent.assets for agent in self.agents]:
            yield from (file for file in text_files(assets) if file.name.endswith(".schema.json"))

    def document(self, file: TextFile) -> Document:
        """The parsed form of one of markdown_files()."""
        return self.documents[file.path]

    def spec(self, file: TextFile) -> Spec:
        """The parsed form of one of spec_files()."""
        return self.specs[file.path]

    @property
    def skill_names(self) -> tuple[str, ...]:
        return tuple(skill.name for skill in self.skills)

    @property
    def agent_names(self) -> tuple[str, ...]:
        return tuple(agent.name for agent in self.agents)

    @property
    def bot_names(self) -> tuple[str, ...]:
        """Bot names as people write them: Umbrella, not umbrella."""
        return tuple(bot.name.capitalize() for bot in self.bots)
