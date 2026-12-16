"""Reads and writes the work configuration folder for an install."""

import os
import shutil
import tempfile
from pathlib import Path
from typing import Sequence, Tuple

from harness_check.application.installation import AGENTS, LEGACY_MARKER, MARKER
from harness_check.domain.installation import Entry, InstallPlan, WorkHomeState


class FilesystemWorkHome:
    """Implements WorkHomeTarget on a folder on disk."""

    def __init__(self, root: Path):
        self._root = root

    def inspect(self, paths: Sequence[str], targets: Sequence[str]) -> WorkHomeState:
        return WorkHomeState(
            root=str(self._root),
            entries={path: _entry(self._root / path) for path in paths},
            managed_agents=self._managed_agents(),
            missing_targets=tuple(target for target in targets if not Path(target).exists()),
        )

    def apply(self, plan: InstallPlan) -> None:
        self._root.mkdir(parents=True, exist_ok=True)
        for link in plan.links:
            _replace_symlink(self._root / link.link, link.target)
        # Everything is rendered before the installed agents are touched, so a failed render leaves them as they were.
        staging = Path(tempfile.mkdtemp(prefix=".agents-staging.", dir=self._root))
        try:
            for agent in plan.agents:
                folder = staging / agent.name
                folder.mkdir()
                (folder / f"{agent.name}.md").write_text(agent.definition, encoding="utf-8")
                for link in agent.folders:
                    (folder / link.link).symlink_to(link.target, target_is_directory=True)
            agents = self._root / AGENTS
            if plan.replace_agents_symlink:
                agents.unlink()
            agents.mkdir(exist_ok=True)
            for name in plan.remove_agents:
                _remove(agents / name)
            marker = agents / MARKER
            marker.write_text("", encoding="utf-8")
            (agents / LEGACY_MARKER).unlink(missing_ok=True)
            for agent in plan.agents:
                (staging / agent.name).rename(agents / agent.name)
                with marker.open("a", encoding="utf-8") as names:
                    names.write(f"{agent.name}\n")
        finally:
            shutil.rmtree(staging, ignore_errors=True)

    def _managed_agents(self) -> Tuple[str, ...]:
        for name in (MARKER, LEGACY_MARKER):
            marker = self._root / AGENTS / name
            if marker.is_file() and not marker.is_symlink():
                return tuple(line for line in marker.read_text(encoding="utf-8").splitlines() if line)
        return ()


def _entry(path: Path) -> Entry:
    is_symlink = path.is_symlink()
    return Entry(exists=is_symlink or path.exists(), is_symlink=is_symlink, is_directory=path.is_dir(),
                 symlink_target=os.path.realpath(path) if is_symlink else "")


def _replace_symlink(link: Path, target: str) -> None:
    """Point link at target in one rename, so the link never goes missing on the way."""
    temporary = link.with_name(f".{link.name}.installing")
    temporary.unlink(missing_ok=True)
    temporary.symlink_to(target)
    os.replace(temporary, link)


def _remove(path: Path) -> None:
    """Remove an installed agent; symlinks inside it are removed, never followed."""
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)
