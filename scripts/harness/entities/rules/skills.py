"""Rules for skills/<name>/: frontmatter, length, sections, links, file names, output specs, effort, diagram links."""

import re
from collections.abc import Iterator, Sequence

from harness.entities.files import Document, TextFile, text_files
from harness.entities.findings import Finding, error
from harness.entities.model import RepositorySnapshot, SkillFolder
from harness.entities.policy import CONTRACT_LABELS, EFFORTS, GOAL_LIMIT, HEURISTIC_LIMIT, SKILL_SECTIONS
from harness.entities.rules.references import check_reference
from harness.entities.rules.sections import check_body, check_links, check_rule_forms, folder_files
from harness.entities.rules.specs import check_specs
from harness.entities.rules.text import line_of

# A Contract paragraph starts with its label, then a comma or colon; labels are matched in the order written.
CONTRACT_LABEL = re.compile("(" + "|".join(map(re.escape, CONTRACT_LABELS)) + ")[,:]")
SKILL_LINK = re.compile(r"\b((?:references|assets)/[a-z0-9_-]+(?:\.[a-z]+)+)\b")


def check_skills(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    for skill in snapshot.skills:
        yield from _check_skill(snapshot, skill)


def _check_skill(snapshot: RepositorySnapshot, skill: SkillFolder) -> Iterator[Finding]:
    if skill.skill_md is None:
        yield error(skill.path, 1, "missing SKILL.md")
        return
    document = snapshot.document(skill.skill_md)
    yield from _check_frontmatter(skill, document)
    yield from check_body(document, "SKILL.md", SKILL_SECTIONS)
    if document.section_names == SKILL_SECTIONS:
        yield from _check_sections(document)
        yield from check_rule_forms(document)
    yield from check_links(
        document,
        skill.path,
        set(SKILL_LINK.findall(document.file.text)),
        folder_files(skill.references, skill.assets),
        lambda file: "",
    )
    yield from _check_reference_names(snapshot, skill)
    yield from check_specs(snapshot, skill.path, skill.assets, "artifact")
    for file in (skill.skill_md, *text_files(skill.references)):
        yield from _check_delegation_effort(snapshot.document(file), snapshot.agent_names)
    yield from _check_no_own_diagram_link(skill, skill.skill_md)


def _check_frontmatter(skill: SkillFolder, document: Document) -> Iterator[Finding]:
    path, fields = document.file.path, document.fields
    if fields.get("name") != skill.name:
        yield error(path, 2, f"name must be {skill.name}")
    if fields.get("disable-model-invocation") is not True:
        yield error(path, 1, "frontmatter must set disable-model-invocation: true")
    if fields.get("effort") not in EFFORTS:
        yield error(path, 1, f"frontmatter must set effort to one of {', '.join(sorted(EFFORTS))}")


def _check_sections(document: Document) -> Iterator[Finding]:
    """The Goal's length, the number of heuristics, and the Contract's paragraphs in order."""
    path = document.file.path
    goal = document.section("Goal")
    if sum(1 for line in goal.lines if line.strip()) > GOAL_LIMIT:
        yield error(path, goal.line, f"Goal is longer than {GOAL_LIMIT} lines")
    heuristics = document.section("Heuristics")
    if len(heuristics.items) > HEURISTIC_LIMIT:
        yield error(path, heuristics.line, f"at most {HEURISTIC_LIMIT} heuristics; move the rest to references/")
    contract = document.section("Contract")
    labels = [
        match.group(1) for match in (CONTRACT_LABEL.match(paragraph.text) for paragraph in contract.paragraphs) if match
    ]
    if [label for label in labels if label != "Scope"] != ["Inputs", "Output", "User gates"] or (
        "Scope" in labels and labels.index("Scope") != 1
    ):
        yield error(
            path,
            contract.line,
            "Contract has paragraphs Inputs, an optional Scope, Output and User gates, in that order",
        )


def _check_reference_names(snapshot: RepositorySnapshot, skill: SkillFolder) -> Iterator[Finding]:
    for name in sorted(skill.references):
        reference = skill.references[name]
        yield from check_reference(
            f"{skill.path}/references/{name}", name, None if reference is None else snapshot.document(reference)
        )


def _check_delegation_effort(document: Document, agents: Sequence[str]) -> Iterator[Finding]:
    """Every step that delegates to a sub-agent names its effort."""
    if not agents:
        return
    names = "|".join(map(re.escape, agents))
    delegation = re.compile(
        rf"\b(?:[Ss]end ({names}) one task|one ({names}) task|instance of ({names})|[Dd]elegate only to ({names}))\b"
    )
    for item in document.items:
        if delegation.search(item.text) and "effort" not in item.text:
            yield error(document.file.path, item.line, "a step that delegates to a sub-agent must name its effort")


def _check_no_own_diagram_link(skill: SkillFolder, skill_md: TextFile) -> Iterator[Finding]:
    own = f"docs/skills/{skill.name}/"
    for file in (skill_md, *text_files(skill.references), *text_files(skill.assets)):
        if own in file.text:
            yield error(file.path, line_of(file.text, own), "skills never link to their diagrams")
