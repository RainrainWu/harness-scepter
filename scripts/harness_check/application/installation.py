"""Plans an install into the work configuration folder, then has the work home port carry it out.

The profile and the skills are symlinked. Agent definitions are rendered instead: they link their
references by absolute path, which depends on this machine's home folder, so the repository writes
that path as a placeholder. Each rendered agent links its references and assets back to the
repository. Real files and folders are never overwritten, and in the agents folder only the agents an
earlier install put there are replaced. Every refusal is decided before anything is written.
"""

from typing import List, Protocol, Sequence, Tuple

from harness_check.application.ports import RepositorySource
from harness_check.domain.installation import InstallPlan, Link, RenderedAgent, WorkHomeState
from harness_check.domain.model import RepositorySnapshot
from harness_check.rules.policy import HOME_PLACEHOLDER

AGENTS = "agents"
MARKER = ".managed-by-install"
# The shell installer's marker: an install it made is still recognized, and the next install replaces it.
LEGACY_MARKER = ".managed-by-install-sh"


class WorkHomeTarget(Protocol):
    def inspect(self, paths: Sequence[str], targets: Sequence[str]) -> WorkHomeState:
        """Read what is at each path in the work configuration folder, the agents an earlier install
        put there, and which of the targets do not exist."""

    def apply(self, plan: InstallPlan) -> None:
        """Carry out an allowed plan, leaving the installed agents as they were if rendering fails."""


def link_targets(repository_root: str) -> Tuple[Link, ...]:
    return (Link("CLAUDE.md", f"{repository_root}/profile/CLAUDE.md"), Link("skills", f"{repository_root}/skills"))


def inspected_paths(snapshot: RepositorySnapshot) -> Tuple[str, ...]:
    paths = ["CLAUDE.md", "skills", AGENTS, f"{AGENTS}/{MARKER}", f"{AGENTS}/{LEGACY_MARKER}"]
    for name in snapshot.agent_names:
        paths += [f"{AGENTS}/{name}", f"{AGENTS}/{name}.md"]
    return tuple(paths)


def plan_installation(snapshot: RepositorySnapshot, state: WorkHomeState, repository_root: str) -> InstallPlan:
    problems: List[str] = []
    warnings: List[str] = []

    links = link_targets(repository_root)
    for relative in ("CLAUDE.md", "skills", AGENTS):
        existing = state.entry(relative)
        if existing.is_symlink and not _inside(existing.symlink_target, repository_root):
            problems.append(f"{state.root}/{relative} links outside this repository, so it is not one this installer "
                            "made; move it aside and re-run")
    for link in links:
        if state.entry(link.link).is_regular:
            problems.append(f"{state.root}/{link.link} exists and is not a symlink; move it aside and re-run")
        if link.target in state.missing_targets:
            warnings.append(f"{link.target} does not exist yet; the link will resolve once it does")

    agents: List[RenderedAgent] = []
    for agent in snapshot.agents:
        source = f"{repository_root}/{agent.path}"
        if agent.definition is None:
            warnings.append(f"skipping {source}, which has no {agent.name}.md")
            continue
        folders = tuple(Link(folder, f"{source}/{folder}")
                        for folder, files in (("references", agent.references), ("assets", agent.assets)) if files)
        agents.append(RenderedAgent(agent.name, agent.definition.text.replace(HOME_PLACEHOLDER, state.root), folders))

    agents_folder = state.entry(AGENTS)
    managed = agents_folder.is_regular and agents_folder.is_directory and any(
        state.entry(f"{AGENTS}/{marker}").is_regular and not state.entry(f"{AGENTS}/{marker}").is_directory
        for marker in (MARKER, LEGACY_MARKER))
    if agents_folder.is_regular and not managed:
        problems.append(f"{state.root}/{AGENTS} exists and was not created by this installer; move it aside and re-run")
    elif managed:
        # A user's own agent can share a name with one the repository adds later, as a folder or as the
        # single <name>.md file that /agents creates; it is never replaced or shadowed.
        for rendered in agents:
            if rendered.name in state.managed_agents:
                continue
            for path in (f"{AGENTS}/{rendered.name}", f"{AGENTS}/{rendered.name}.md"):
                if state.entry(path).exists:
                    problems.append(f"{state.root}/{path} was not installed by this installer, and the repository "
                                    f"has an agent named {rendered.name}; move it aside and re-run")

    return InstallPlan(
        links=links,
        agents=tuple(agents),
        remove_agents=tuple(name for name in state.managed_agents if _is_plain_folder_name(name)) if managed else (),
        # Earlier versions linked the whole agents folder; that link is replaced by a real folder.
        replace_agents_symlink=agents_folder.is_symlink,
        problems=tuple(problems),
        warnings=tuple(warnings),
    )


def _inside(path: str, folder: str) -> bool:
    return path == folder or path.startswith(folder.rstrip("/") + "/")


def _is_plain_folder_name(name: str) -> bool:
    return bool(name) and "/" not in name and not name.startswith(".")


class InstallService:
    def __init__(self, repository: RepositorySource, work_home: WorkHomeTarget, repository_root: str):
        self._repository = repository
        self._work_home = work_home
        self._repository_root = repository_root

    def run(self) -> InstallPlan:
        snapshot = self._repository.snapshot()
        targets = [link.target for link in link_targets(self._repository_root)]
        state = self._work_home.inspect(inspected_paths(snapshot), targets)
        plan = plan_installation(snapshot, state, self._repository_root)
        if plan.allowed:
            self._work_home.apply(plan)
        return plan
