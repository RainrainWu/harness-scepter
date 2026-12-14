"""Runs every rule against a snapshot built from the ports."""

from dataclasses import dataclass, replace
from typing import Callable, Iterable, Optional, Sequence, Tuple

from harness_check.domain.findings import Finding, Severity
from harness_check.domain.model import RepositorySnapshot
from harness_check.rules import ALL_RULES
from harness_check.application.ports import ChangeSource, DenyListSource, RepositorySource

Rule = Callable[[RepositorySnapshot], Iterable[Finding]]


@dataclass(frozen=True)
class CheckResult:
    findings: Tuple[Finding, ...]
    skills: int
    agents: int
    bots: int

    @property
    def errors(self) -> Tuple[Finding, ...]:
        return tuple(f for f in self.findings if f.severity is Severity.ERROR)

    @property
    def warnings(self) -> Tuple[Finding, ...]:
        return tuple(f for f in self.findings if f.severity is Severity.WARNING)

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

    def run(self, base: Optional[str] = None) -> CheckResult:
        snapshot = replace(self._repository.snapshot(),
                           changes=self._changes.changed_since(base) if base else None,
                           deny_list=self._deny_list.load())
        return check(snapshot, self._rules)


def check(snapshot: RepositorySnapshot, rules: Sequence[Rule] = ALL_RULES) -> CheckResult:
    findings = tuple(finding for rule in rules for finding in rule(snapshot))
    return CheckResult(findings, len(snapshot.skills), len(snapshot.agents), len(snapshot.bots))
