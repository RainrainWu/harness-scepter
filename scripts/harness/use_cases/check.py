"""The check use case: read the repository through the ports, parse what the rules read, and run every rule."""

from collections.abc import Callable, Iterable, Sequence

from harness.entities.findings import Finding, Severity
from harness.entities.model import DenyList, DenyListTerms, DenyListUnusable, RepositorySnapshot
from harness.entities.rules import ALL_RULES
from harness.entities.value import Value
from harness.use_cases.ports import ChangeSource, DenyListSource, DocumentReader, RepositorySource, SpecReader

Rule = Callable[[RepositorySnapshot], Iterable[Finding]]


class CheckResult(Value):
    findings: tuple[Finding, ...]
    skills: int
    agents: int
    bots: int

    @property
    def errors(self) -> tuple[Finding, ...]:
        return tuple(finding for finding in self.findings if finding.severity is Severity.ERROR)

    @property
    def warnings(self) -> tuple[Finding, ...]:
        return tuple(finding for finding in self.findings if finding.severity is Severity.WARNING)

    @property
    def passed(self) -> bool:
        return not self.errors


class CheckService:
    def __init__(
        self,
        repository: RepositorySource,
        changes: ChangeSource,
        deny_list: DenyListSource,
        documents: DocumentReader,
        specs: SpecReader,
        rules: Sequence[Rule] = ALL_RULES,
    ) -> None:
        self._repository = repository
        self._changes = changes
        self._deny_list = deny_list
        self._documents = documents
        self._specs = specs
        self._rules = rules

    def run(self, base: str | None = None, require_deny_list: bool = False) -> CheckResult:
        deny_list = self._deny_list.load()
        snapshot = parsed(self._repository.snapshot(), self._documents, self._specs).replace(
            changes=self._changes.changed_since(base) if base else None,
            deny_list=_required(deny_list) if require_deny_list else deny_list,
        )
        return check(snapshot, self._rules)


def parsed(snapshot: RepositorySnapshot, documents: DocumentReader, specs: SpecReader) -> RepositorySnapshot:
    """The snapshot with every file the rules read as Markdown or as a spec parsed, replacing any earlier parse."""
    return snapshot.replace(
        documents={file.path: documents.document(file) for file in snapshot.markdown_files()},
        specs={file.path: specs.spec(file) for file in snapshot.spec_files()},
    )


def _required(deny_list: DenyList) -> DenyList:
    """A required deny list that is not set, or holds no terms, cannot be used: the scan would pass on nothing."""
    if isinstance(deny_list, DenyListTerms) and not deny_list.terms:
        return DenyListUnusable(reason="the deny list is required but holds no terms")
    if not isinstance(deny_list, (DenyListTerms, DenyListUnusable)):
        return DenyListUnusable(
            reason="the deny list is required: set HARNESS_DENY_LIST to a file outside this repository"
        )
    return deny_list


def check(snapshot: RepositorySnapshot, rules: Sequence[Rule] = ALL_RULES) -> CheckResult:
    findings = tuple(finding for rule in rules for finding in rule(snapshot))
    return CheckResult(
        findings=findings, skills=len(snapshot.skills), agents=len(snapshot.agents), bots=len(snapshot.bots)
    )
