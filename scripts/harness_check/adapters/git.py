"""Git-backed sources: tracked files, and the files changed since a base ref."""

import subprocess
from pathlib import Path
from typing import Tuple

from harness_check.domain.model import ChangeSet


class GitRepository:
    """Implements ChangeSource, and lists tracked files for the work-content scan."""

    def __init__(self, root: Path):
        self._root = root

    def tracked_paths(self) -> Tuple[str, ...]:
        result = subprocess.run(["git", "-C", str(self._root), "ls-files"], capture_output=True, text=True)
        return tuple(result.stdout.split())

    def changed_since(self, base: str) -> ChangeSet:
        try:
            result = subprocess.run(["git", "-C", str(self._root), "diff", "--name-only", base],
                                    capture_output=True, text=True, check=True)
        except (OSError, subprocess.CalledProcessError) as failure:
            return ChangeSet(base, error=str(failure))
        return ChangeSet(base, tuple(result.stdout.split()))
