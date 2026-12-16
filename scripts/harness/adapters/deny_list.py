"""Reads the work-content deny list named by an environment variable, kept outside the repository.

When the variable is not set, there is no deny list, which counts as one with no terms.
"""

from collections.abc import Mapping
from pathlib import Path

from harness.entities.model import DenyList, DenyListTerms, DenyListUnusable

VARIABLE = "HARNESS_DENY_LIST"


class EnvironmentDenyList:
    """Implements DenyListSource: one term per line, # starts a comment."""

    def __init__(self, environment: Mapping[str, str], repository_root: Path) -> None:
        self._environment = environment
        self._root = repository_root.resolve()

    def load(self) -> DenyList:
        configured = self._environment.get(VARIABLE)
        if not configured:
            return DenyListTerms(terms=())
        path = Path(configured).expanduser()
        if not path.is_file():
            return DenyListUnusable(reason=f"{VARIABLE} points to {path}, which is not a file")
        if self._root in path.resolve().parents:
            return DenyListUnusable(reason="the deny list must live outside this repository")
        terms = tuple(
            line.strip()
            for line in path.read_text(encoding="utf-8").split("\n")
            if line.strip() and not line.strip().startswith("#")
        )
        return DenyListTerms(terms=terms)
