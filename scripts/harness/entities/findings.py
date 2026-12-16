"""What a rule reports."""

from dataclasses import dataclass
from enum import Enum


class Severity(Enum):
    ERROR = "error"
    WARNING = "warning"


@dataclass(frozen=True)
class Finding:
    """One problem: a path relative to the repository root, a line, and a message.

    An error fails the run; a warning is printed and never fails it. A finding about the
    repository as a whole uses the path "." and the line 1; a warning without a place leaves
    both empty.
    """

    message: str
    path: str = ""
    line: int = 0
    severity: Severity = Severity.ERROR


def error(path: str, line: int, message: str) -> Finding:
    return Finding(message=message, path=path, line=line, severity=Severity.ERROR)


def warning(message: str, path: str = "") -> Finding:
    return Finding(message=message, path=path, severity=Severity.WARNING)
