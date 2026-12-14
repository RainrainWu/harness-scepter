"""Rules for bots/<name>/SOUL.md: presence, length and sections."""

from typing import Iterator

from harness_check.domain.findings import Finding, error
from harness_check.domain.model import RepositorySnapshot
from harness_check.rules.policy import SOUL_LIMIT, SOUL_SECTIONS


def check_souls(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    for bot in snapshot.bots:
        if bot.soul is None:
            yield error(bot.path, 1, "missing SOUL.md")
            continue
        lines = bot.soul.lines
        if len(lines) >= SOUL_LIMIT:
            yield error(bot.soul.path, SOUL_LIMIT, f"SOUL.md is {len(lines)} lines; keep it under {SOUL_LIMIT}")
        headings = tuple(line[3:].strip() for line in lines if line.startswith("## "))
        if headings != SOUL_SECTIONS:
            yield error(bot.soul.path, 1, f"sections must be {', '.join(SOUL_SECTIONS)} in that order; "
                                          f"found {', '.join(headings) or 'none'}")
