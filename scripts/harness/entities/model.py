"""A read-only snapshot of the parts of harness-scepter that the rules look at."""

from dataclasses import dataclass, field
from typing import Dict, Iterator, Mapping, Optional, Tuple, Union

from harness.entities.files import Document, FolderFiles, Spec, TextFile, text_files


@dataclass(frozen=True)
class SkillFolder:
    """skills/<name>/: its SKILL.md, and every file under references/ and assets/ by name."""

    name: str
    skill_md: Optional[TextFile]
    references: FolderFiles = field(default_factory=dict)
    assets: FolderFiles = field(default_factory=dict)

    @property
    def path(self) -> str:
        return f"skills/{self.name}"


@dataclass(frozen=True)
class AgentFolder:
    """agents/<name>/: its definition, and every file under references/ and assets/ by name."""

    name: str
    definition: Optional[TextFile]
    references: FolderFiles = field(default_factory=dict)
    assets: FolderFiles = field(default_factory=dict)

    @property
    def path(self) -> str:
        return f"agents/{self.name}"


@dataclass(frozen=True)
class BotFolder:
    """bots/<name>/: its SOUL.md and the names of every file in it."""

    name: str
    soul: Optional[TextFile]
    file_names: Tuple[str, ...] = ()

    @property
    def path(self) -> str:
        return f"bots/{self.name}"


@dataclass(frozen=True)
class DiagramFolder:
    """docs/skills/<skill>/: diagram sources by mode, and the modes with an exported SVG."""

    skill: str
    sources: Dict[str, TextFile] = field(default_factory=dict)
    exports: Tuple[str, ...] = ()


@dataclass(frozen=True)
class ChangeSet:
    """The files changed since a base ref, or the error that stopped the comparison."""

    base: str
    changed_files: Tuple[str, ...] = ()
    error: Optional[str] = None


@dataclass(frozen=True)
class DenyListNotConfigured:
    """No deny list is set, so the work-content scan is skipped."""


@dataclass(frozen=True)
class DenyListUnusable:
    """A deny list is set or required, but cannot be used, and why."""

    reason: str


@dataclass(frozen=True)
class DenyListTerms:
    """Work-content terms read from outside the repository."""

    terms: Tuple[str, ...]


DenyList = Union[DenyListNotConfigured, DenyListUnusable, DenyListTerms]


@dataclass(frozen=True)
class RepositorySnapshot:
    skills: Tuple[SkillFolder, ...]
    agents: Tuple[AgentFolder, ...]
    bots: Tuple[BotFolder, ...]
    diagrams: Dict[str, DiagramFolder]
    readme: TextFile
    claude_md: TextFile
    top_level_entries: Tuple[str, ...] = ()
    tracked_text_files: Tuple[TextFile, ...] = ()
    changes: Optional[ChangeSet] = None
    deny_list: DenyList = DenyListNotConfigured()
    documents: Mapping[str, Document] = field(default_factory=dict)
    specs: Mapping[str, Spec] = field(default_factory=dict)

    def markdown_files(self) -> Iterator[TextFile]:
        """Every file the rules read as Markdown.

        That is each SKILL.md, agent definition and SOUL.md, the skills' and agents' references, and CLAUDE.md.
        """
        for skill in self.skills:
            yield from (skill.skill_md, *text_files(skill.references)) if skill.skill_md else text_files(skill.references)
        for agent in self.agents:
            yield from (agent.definition, *text_files(agent.references)) if agent.definition else text_files(agent.references)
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
    def skill_names(self) -> Tuple[str, ...]:
        return tuple(skill.name for skill in self.skills)

    @property
    def agent_names(self) -> Tuple[str, ...]:
        return tuple(agent.name for agent in self.agents)

    @property
    def bot_names(self) -> Tuple[str, ...]:
        """Bot names as people write them: Umbrella, not umbrella."""
        return tuple(bot.name.capitalize() for bot in self.bots)
