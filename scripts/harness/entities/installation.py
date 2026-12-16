"""What installing into the work configuration folder looks at, and what it plans to do there."""

from typing import Dict, Tuple, Union

from pydantic import Field

from harness.entities.value import Value

AGENTS = "agents"


class Missing(Value):
    """Nothing is at the path."""


class RegularFile(Value):
    """A real file, not a symlink."""


class Folder(Value):
    """A real folder, not a symlink."""


class Symlink(Value):
    """A symlink, broken or not, and the absolute path it resolves to."""

    target: str


Entry = Union[Missing, RegularFile, Folder, Symlink]


class WorkHomeState(Value):
    """The work configuration folder as it is now.

    entries holds every path the plan asks about, relative to root; a path left out holds nothing.
    agents_managed says the agents folder is a real folder an earlier install created, and
    managed_agents lists the agents that install put there.
    missing_targets lists the link targets in the repository that do not exist yet.
    """

    root: str
    entries: Dict[str, Entry] = Field(default_factory=dict)
    agents_managed: bool = False
    managed_agents: Tuple[str, ...] = ()
    missing_targets: Tuple[str, ...] = ()

    def entry(self, relative: str) -> Entry:
        return self.entries.get(relative, Missing())


class Link(Value):
    """A symlink to create or replace: the link, relative to the work configuration folder, and its absolute target."""

    link: str
    target: str


class RenderedAgent(Value):
    """An agent definition with its placeholder replaced, and the repository folders its install links to by name."""

    name: str
    definition: str
    folders: Tuple[Link, ...] = ()


class InstallPlan(Value):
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
