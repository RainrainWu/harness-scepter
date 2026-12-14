"""The roster in CLAUDE.md lists exactly the bots, skills and sub-agents in their folders."""

import re
from typing import Iterator

from harness_check.domain.findings import Finding, error
from harness_check.domain.model import RepositorySnapshot
from harness_check.rules.text import line_of


def check_roster(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    claude = snapshot.claude_md
    text = claude.text
    roster = text.split("## Roster", 1)[1].split("\n## ", 1)[0] if "## Roster" in text else ""
    expected = (("Bots", snapshot.bot_names), ("Skills", snapshot.skill_names), ("Sub-agents", snapshot.agent_names))
    for label, actual in expected:
        match = re.search(rf"- {label} \(created\):(.*?)(?=\n- |\Z)", roster, re.S)
        if not match:
            yield error(claude.path, line_of(text, "## Roster"), f"roster has no {label} line")
            continue
        listed = sorted(name.strip() for name in match.group(1).replace("\n", " ").split(",") if name.strip())
        if listed != sorted(actual):
            yield error(claude.path, line_of(text, f"- {label} (created)"),
                        f"{label} roster lists {', '.join(listed)}; the folders hold {', '.join(sorted(actual))}")
