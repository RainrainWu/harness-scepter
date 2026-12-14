"""What the service needs from the outside world, as interfaces the adapters implement."""

from typing import Protocol

from harness_check.domain.model import ChangeSet, DenyList, RepositorySnapshot


class RepositorySource(Protocol):
    def snapshot(self) -> RepositorySnapshot:
        """Read the repository into a snapshot, without changes or a deny list."""


class ChangeSource(Protocol):
    def changed_since(self, base: str) -> ChangeSet:
        """List the files changed since base, or say why that failed."""


class DenyListSource(Protocol):
    def load(self) -> DenyList:
        """Read the work-content terms, or say that none are configured or why they cannot be read."""
