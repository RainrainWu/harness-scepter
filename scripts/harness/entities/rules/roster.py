"""The roster in CLAUDE.md lists exactly the bots, skills and sub-agents in their folders."""

import re
from collections.abc import Iterator

from harness.entities.findings import Finding, error
from harness.entities.model import RepositorySnapshot


def check_roster(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    claude = snapshot.claude_md
    document = snapshot.document(claude)
    if "Roster" not in document.section_names:
        yield error(claude.path, 1, "CLAUDE.md has no Roster section")
        return
    roster = document.section("Roster")
    expected = (("Bots", snapshot.bot_names), ("Skills", snapshot.skill_names), ("Sub-agents", snapshot.agent_names))
    for label, actual in expected:
        line = re.compile(rf"{label} \(created\):(.*)")
        matches = [(item, match) for item in roster.items for match in [line.fullmatch(item.text)] if match]
        if not matches:
            yield error(claude.path, roster.line, f"roster has no {label} line")
            continue
        item, match = matches[0]
        listed = sorted(name.strip() for name in match.group(1).split(",") if name.strip())
        if listed != sorted(actual):
            yield error(
                claude.path,
                item.line,
                f"{label} roster lists {', '.join(listed)}; the folders hold {', '.join(sorted(actual))}",
            )
