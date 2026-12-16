"""What the use cases need from the outside world, as interfaces the adapters implement."""

from collections.abc import Sequence
from typing import Protocol

from harness.entities.files import Document, Spec, TextFile
from harness.entities.installation import InstallPlan, WorkHomeState
from harness.entities.model import ChangeSet, DenyList, RepositorySnapshot


class RepositorySource(Protocol):
    def snapshot(self) -> RepositorySnapshot:
        """Read the repository into a snapshot, without changes or a deny list."""


class ChangeSource(Protocol):
    def changed_since(self, base: str) -> ChangeSet:
        """List the files changed since base, or say why that failed."""


class DenyListSource(Protocol):
    def load(self) -> DenyList:
        """Read the work-content terms, or say that none are configured or why they cannot be read."""


class DocumentReader(Protocol):
    def document(self, file: TextFile) -> Document:
        """Parse a Markdown file: its frontmatter, sections, list items, paragraphs and tables."""


class SpecReader(Protocol):
    def spec(self, file: TextFile) -> Spec:
        """Parse an output spec, and say why it is not valid JSON or not a valid JSON Schema."""


class WorkHomeTarget(Protocol):
    def inspect(self, paths: Sequence[str], targets: Sequence[str]) -> WorkHomeState:
        """Read what is at each path in the work configuration folder and which targets do not exist.

        Also read whether an earlier install created the agents folder, and which agents it put there.
        """

    def apply(self, plan: InstallPlan) -> None:
        """Carry out an allowed plan, leaving the installed agents as they were if rendering fails."""
