"""Rules for bots/<name>/SOUL.md: presence, length and sections."""

from collections.abc import Iterator

from harness.entities.findings import Finding, error
from harness.entities.model import RepositorySnapshot
from harness.entities.policy import SOUL_LIMIT, SOUL_SECTIONS


def check_souls(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    for bot in snapshot.bots:
        if bot.soul is None:
            yield error(bot.path, 1, "missing SOUL.md")
            continue
        lines = bot.soul.lines
        if len(lines) >= SOUL_LIMIT:
            yield error(bot.soul.path, SOUL_LIMIT, f"SOUL.md is {len(lines)} lines; keep it under {SOUL_LIMIT}")
        headings = snapshot.document(bot.soul).section_names
        if headings != SOUL_SECTIONS:
            yield error(
                bot.soul.path,
                1,
                f"sections must be {', '.join(SOUL_SECTIONS)} in that order; found {', '.join(headings) or 'none'}",
            )
