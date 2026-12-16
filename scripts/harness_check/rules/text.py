"""Pure helpers for reading Markdown the way the rules need it."""

import re
from dataclasses import dataclass
from typing import Dict, Iterator, List, Tuple

from harness_check.domain.model import TextFile


@dataclass(frozen=True)
class Frontmatter:
    """A file's frontmatter fields, how many lines it spans, and the body after it."""

    fields: Dict[str, str]
    line_count: int
    body: Tuple[str, ...]
    problem: str = ""


def parse_frontmatter(file: TextFile) -> Frontmatter:
    lines = file.lines
    if not lines or lines[0] != "---":
        return Frontmatter({}, 0, lines, "missing frontmatter")
    if "---" not in lines[1:]:
        return Frontmatter({}, 0, lines, "frontmatter is not closed")
    end = lines.index("---", 1)
    fields = {}
    for line in lines[1:end]:
        match = re.match(r"^([A-Za-z-]+):\s*(.*)$", line)
        if match:
            fields[match.group(1)] = match.group(2).strip().strip('"')
    return Frontmatter(fields, end + 1, lines[end + 1:])


def line_of(text: str, needle: str) -> int:
    index = text.find(needle)
    return text.count("\n", 0, index) + 1 if index >= 0 else 1


def list_items(lines: Tuple[str, ...]) -> Iterator[Tuple[int, str]]:
    """Yield (first line number, text) for each list item, joining its wrapped continuation lines."""
    start = 0
    parts: List[str] = []
    for number, line in enumerate(lines, 1):
        if re.match(r"^\s*(\d+\.|-) ", line):
            if parts:
                yield start, " ".join(parts)
            start, parts = number, [line.strip()]
        elif parts and line.startswith(" ") and line.strip():
            parts.append(line.strip())
        else:
            if parts:
                yield start, " ".join(parts)
            start, parts = 0, []
    if parts:
        yield start, " ".join(parts)
