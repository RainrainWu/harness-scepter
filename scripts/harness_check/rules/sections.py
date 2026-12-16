"""Shared checks for markdown sections: their order, and the forms of invariants and heuristics."""

from typing import Dict, Iterator, List, Optional, Tuple

from harness_check.domain.findings import Finding, error
from harness_check.rules.text import list_items

Sections = Dict[str, Tuple[int, Tuple[str, ...]]]


def split_sections(path: str, body: Tuple[str, ...], offset: int, expected: Tuple[str, ...],
                   findings: List[Finding]) -> Optional[Sections]:
    """Map each level-two heading to its start line and lines, or record a finding when the order differs."""
    headings = [(number, line[3:].strip()) for number, line in enumerate(body, 1) if line.startswith("## ")]
    names = tuple(name for _, name in headings)
    if names != expected:
        findings.append(error(path, offset + 1, f"sections must be {', '.join(expected)} in that order; "
                                                f"found {', '.join(names)}"))
        return None
    bounds = [number for number, _ in headings] + [len(body) + 1]
    return {name: (start, body[start:end - 1]) for (start, name), end in zip(headings, bounds[1:])}


def check_rule_forms(path: str, offset: int, sections: Sections) -> Iterator[Finding]:
    """Invariants read "Never …, because …"; heuristics read "Prefer …, unless …" and live only under Heuristics."""
    start, invariants = sections["Invariants"]
    if not list(list_items(invariants)):
        yield error(path, offset + start, 'Invariants needs at least one "Never …, because …" rule')
    for number, item in list_items(invariants):
        if not (item.startswith("- Never ") and " because " in item):
            yield error(path, offset + start + number, "an invariant reads \"Never …, because …\"")
    start, heuristics = sections["Heuristics"]
    items = list(list_items(heuristics))
    prose = " ".join(line.strip() for line in heuristics if line.strip())
    if not items and not (prose.startswith("None of its own:") and "references/" in prose):
        yield error(path, offset + start,
                    'with no heuristics, write "None of its own:" and name the reference that holds the judgment')
    for number, item in items:
        if not (item.startswith("- Prefer ") and " unless " in item):
            yield error(path, offset + start + number, "a heuristic reads \"Prefer …, unless …\"")
    for name, (start, lines) in sections.items():
        if name == "Heuristics":
            continue
        for number, item in list_items(lines):
            if " prefer " in f" {item.lower()}" and " unless " in item:
                yield error(path, offset + start + number, "a \"prefer … unless\" rule belongs under Heuristics")
