"""Reads what git tracks and what changed, from the repository root."""

import subprocess
from pathlib import Path

from harness.entities.model import ChangeSet


class GitError(Exception):
    """git could not list the tracked files, so no file-content rule could run."""


class GitRepository:
    """Implements ChangeSource, and lists tracked files for FilesystemRepository."""

    def __init__(self, root: Path) -> None:
        self._root = root

    def tracked_paths(self) -> tuple[str, ...]:
        """Every tracked path, exactly as written: NUL-separated, so spaces and non-ASCII names survive."""
        try:
            return _paths(self._git(["ls-files", "-z"]))
        except (OSError, subprocess.CalledProcessError) as failure:
            raise GitError(f"git ls-files failed: {_reason(failure)}") from failure

    def changed_since(self, base: str) -> ChangeSet:
        try:
            output = self._git(["diff", "--name-only", "-z", "--end-of-options", base])
        except (OSError, subprocess.CalledProcessError) as failure:
            return ChangeSet(base=base, error=_reason(failure))
        return ChangeSet(base=base, changed_files=_paths(output))

    def _git(self, arguments: list[str]) -> str:
        return subprocess.run(
            ["git", "-C", str(self._root), "-c", "core.quotePath=false", *arguments],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        ).stdout


def _paths(output: str) -> tuple[str, ...]:
    return tuple(path for path in output.split("\0") if path)


def _reason(failure: Exception) -> str:
    if isinstance(failure, subprocess.CalledProcessError) and failure.stderr:
        return str(failure.stderr).strip()
    return str(failure)
