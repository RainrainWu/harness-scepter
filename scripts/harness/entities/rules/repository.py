"""Repository-wide rules: no git hooks, and no work content."""

import re
from collections.abc import Iterator

from harness.entities.findings import Finding, error, warning
from harness.entities.model import DenyListTerms, DenyListUnusable, RepositorySnapshot
from harness.entities.policy import HOOK_DIRECTORIES


def check_no_hooks(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    for name in HOOK_DIRECTORIES:
        if name in snapshot.top_level_entries:
            yield error(name, 1, "this repository ships no git hooks")


# Embedded binary data, such as a font in an exported diagram: random letters that can spell a short term.
BASE64_DATA = re.compile(r"data:[\w.+/-]+;base64,[A-Za-z0-9+/=]+")


def check_work_content(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    """Fail on any deny-listed term; the message never repeats the term, so logs stay clean."""
    deny_list = snapshot.deny_list
    if isinstance(deny_list, DenyListUnusable):
        yield error(".", 1, deny_list.reason)
        return
    if not isinstance(deny_list, DenyListTerms):
        yield warning("work-content scan skipped: set HARNESS_DENY_LIST to a deny-list file outside this repository")
        return
    if not deny_list.terms:
        return
    pattern = re.compile("|".join(re.escape(term) for term in deny_list.terms), re.IGNORECASE)
    for file in snapshot.tracked_text_files:
        for number, line in enumerate(file.lines, 1):
            if pattern.search(BASE64_DATA.sub("data:", line)):
                yield error(file.path, number, "contains a deny-listed work-content term")
