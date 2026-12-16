"""Checks shared by skills and agents: frontmatter, body length, sections, rule forms, links and output specs."""

from typing import AbstractSet, Callable, Iterator, Tuple

from harness.domain.findings import Finding, error
from harness.domain.model import FolderFiles
from harness.domain.policy import BODY_LIMIT
from harness.rules.markdown import Document
from harness.rules.text import line_of


def check_body(document: Document, label: str, expected_sections: Tuple[str, ...]) -> Iterator[Finding]:
    """Readable frontmatter, a body within the limit, and the expected level-two sections in order."""
    path = document.file.path
    if document.problem:
        yield error(path, 1, document.problem)
    if len(document.body) > BODY_LIMIT:
        yield error(path, document.body_start + BODY_LIMIT + 1,
                    f"{label} body is {len(document.body)} lines; the limit is {BODY_LIMIT}")
    if document.section_names != expected_sections:
        yield error(path, document.body_start + 1, f"sections must be {', '.join(expected_sections)} in that order; "
                                                   f"found {', '.join(document.section_names)}")


def check_rule_forms(document: Document) -> Iterator[Finding]:
    """Invariants read "Never …, because …"; heuristics read "Prefer …, unless …" and live only under Heuristics."""
    path = document.file.path
    invariants = document.section("Invariants")
    if not invariants.items:
        yield error(path, invariants.line, 'Invariants needs at least one "Never …, because …" rule')
    for item in invariants.items:
        if not (item.text.startswith("Never ") and " because " in item.text):
            yield error(path, item.line, "an invariant reads \"Never …, because …\"")
    heuristics = document.section("Heuristics")
    prose = " ".join(line.strip() for line in heuristics.lines if line.strip())
    if not heuristics.items and not (prose.startswith("None of its own:") and "references/" in prose):
        yield error(path, heuristics.line,
                    'with no heuristics, write "None of its own:" and name the reference that holds the judgment')
    for item in heuristics.items:
        if not (item.text.startswith("Prefer ") and " unless " in item.text):
            yield error(path, item.line, "a heuristic reads \"Prefer …, unless …\"")
    for section in document.sections:
        if section.name == "Heuristics":
            continue
        for item in section.items:
            if " prefer " in f" {item.text.lower()}" and " unless " in item.text:
                yield error(path, item.line, "a \"prefer … unless\" rule belongs under Heuristics")


def check_links(document: Document, folder: str, linked: AbstractSet[str], present: AbstractSet[str],
                how_to_link: Callable[[str], str]) -> Iterator[Finding]:
    """Every linked file exists and every file is linked; both are paths relative to folder, such as references/x.md."""
    text = document.file.text
    for link in sorted(linked - present):
        yield error(document.file.path, line_of(text, link), f"links {link}, which does not exist")
    for file in sorted(present - linked):
        yield error(f"{folder}/{file}", 1, f"not linked from {document.file.name}{how_to_link(file)}")


def folder_files(references: FolderFiles, assets: FolderFiles) -> AbstractSet[str]:
    return {f"references/{name}" for name in references} | {f"assets/{name}" for name in assets}
