"""Runs every rule against a snapshot built from the ports."""

from dataclasses import dataclass, replace
from typing import Callable, Iterable, Optional, Sequence, Tuple

from harness.domain.findings import Finding, Severity
from harness.application.ports import ChangeSource, DenyListSource, RepositorySource
from harness.domain.model import DenyList, DenyListTerms, DenyListUnusable, RepositorySnapshot
from harness.rules import ALL_RULES

Rule = Callable[[RepositorySnapshot], Iterable[Finding]]


@dataclass(frozen=True)
class CheckResult:
    findings: Tuple[Finding, ...]
    skills: int
    agents: int
    bots: int

    @property
    def errors(self) -> Tuple[Finding, ...]:
        return tuple(finding for finding in self.findings if finding.severity is Severity.ERROR)

    @property
    def warnings(self) -> Tuple[Finding, ...]:
        return tuple(finding for finding in self.findings if finding.severity is Severity.WARNING)

    @property
    def passed(self) -> bool:
        return not self.errors


class CheckService:
    def __init__(self, repository: RepositorySource, changes: ChangeSource, deny_list: DenyListSource,
                 rules: Sequence[Rule] = ALL_RULES):
        self._repository = repository
        self._changes = changes
        self._deny_list = deny_list
        self._rules = rules

    def run(self, base: Optional[str] = None, require_deny_list: bool = False) -> CheckResult:
        deny_list = self._deny_list.load()
        snapshot = replace(self._repository.snapshot(),
                           changes=self._changes.changed_since(base) if base else None,
                           deny_list=_required(deny_list) if require_deny_list else deny_list)
        return check(snapshot, self._rules)


def _required(deny_list: DenyList) -> DenyList:
    """A required deny list that is not set, or holds no terms, cannot be used: the scan would pass on nothing."""
    if isinstance(deny_list, DenyListTerms) and not deny_list.terms:
        return DenyListUnusable("the deny list is required but holds no terms")
    if not isinstance(deny_list, (DenyListTerms, DenyListUnusable)):
        return DenyListUnusable("the deny list is required: set HARNESS_DENY_LIST to a file outside this repository")
    return deny_list


def check(snapshot: RepositorySnapshot, rules: Sequence[Rule] = ALL_RULES) -> CheckResult:
    findings = tuple(finding for rule in rules for finding in rule(snapshot))
    return CheckResult(findings, len(snapshot.skills), len(snapshot.agents), len(snapshot.bots))
