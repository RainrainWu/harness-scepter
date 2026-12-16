"""What installing into the work configuration folder looks at, and what it plans to do there."""

from dataclasses import dataclass, field
from typing import Dict, Tuple


@dataclass(frozen=True)
class Entry:
    """What is at one path: anything at all (a broken symlink included), and whether it is a symlink or a folder."""

    exists: bool = False
    is_symlink: bool = False
    is_directory: bool = False
    symlink_target: str = ""  # Where a symlink resolves to, as an absolute path; empty otherwise.

    @property
    def is_regular(self) -> bool:
        """A real file or folder, not a symlink."""
        return self.exists and not self.is_symlink


@dataclass(frozen=True)
class WorkHomeState:
    """The work configuration folder as it is now.

    entries holds every path the plan asks about, relative to root; a path left out holds nothing.
    managed_agents lists the agents an earlier install put there, read from its marker file.
    missing_targets lists the link targets in the repository that do not exist yet.
    """

    root: str
    entries: Dict[str, Entry] = field(default_factory=dict)
    managed_agents: Tuple[str, ...] = ()
    missing_targets: Tuple[str, ...] = ()

    def entry(self, relative: str) -> Entry:
        return self.entries.get(relative, Entry())


@dataclass(frozen=True)
class Link:
    """A symlink to create or replace: the link, relative to the work configuration folder, and its absolute target."""

    link: str
    target: str


@dataclass(frozen=True)
class RenderedAgent:
    """An agent definition with its placeholder replaced, and the repository folders its install links to by name."""

    name: str
    definition: str
    folders: Tuple[Link, ...] = ()


@dataclass(frozen=True)
class InstallPlan:
    """Everything an install does, decided before anything is written.

    problems are refusals: when there is one, nothing is written. warnings never stop the install.
    """

    links: Tuple[Link, ...] = ()
    agents: Tuple[RenderedAgent, ...] = ()
    remove_agents: Tuple[str, ...] = ()
    replace_agents_symlink: bool = False
    problems: Tuple[str, ...] = ()
    warnings: Tuple[str, ...] = ()

    @property
    def allowed(self) -> bool:
        return not self.problems
