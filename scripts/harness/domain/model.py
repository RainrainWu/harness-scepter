"""A read-only snapshot of the parts of harness-scepter that the rules look at."""

from dataclasses import dataclass, field
from typing import Dict, Mapping, Optional, Tuple, Union


@dataclass(frozen=True)
class TextFile:
    """A file's path, relative to the repository root, and its text."""

    path: str
    text: str

    @property
    def lines(self) -> Tuple[str, ...]:
        lines = self.text.split("\n")
        return tuple(lines[:-1] if lines and lines[-1] == "" else lines)

    @property
    def name(self) -> str:
        return self.path.rsplit("/", 1)[-1]


# Every file in a folder by name; None for a file that is not UTF-8 text.
FolderFiles = Mapping[str, Optional[TextFile]]


def text_files(files: FolderFiles) -> Tuple[TextFile, ...]:
    """The files that are text, in name order."""
    return tuple(file for _, file in sorted(files.items()) if file is not None)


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
