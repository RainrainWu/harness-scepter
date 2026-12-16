"""Rules for bots/<name>/SOUL.md: presence, length and sections."""

from typing import Iterator

from harness.domain.findings import Finding, error
from harness.domain.model import RepositorySnapshot
from harness.domain.policy import SOUL_LIMIT, SOUL_SECTIONS
from harness.rules.markdown import parse


def check_souls(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    for bot in snapshot.bots:
        if bot.soul is None:
            yield error(bot.path, 1, "missing SOUL.md")
            continue
        lines = bot.soul.lines
        if len(lines) >= SOUL_LIMIT:
            yield error(bot.soul.path, SOUL_LIMIT, f"SOUL.md is {len(lines)} lines; keep it under {SOUL_LIMIT}")
        headings = parse(bot.soul).section_names
        if headings != SOUL_SECTIONS:
            yield error(bot.soul.path, 1, f"sections must be {', '.join(SOUL_SECTIONS)} in that order; "
                                          f"found {', '.join(headings) or 'none'}")
