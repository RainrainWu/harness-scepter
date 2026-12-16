"""Rules for skills/<name>/: frontmatter, length, sections, links, file names, output specs, effort, diagram links."""

import re
from typing import Iterator, List, Sequence

from harness_check.domain.findings import Finding, error
from harness_check.domain.model import RepositorySnapshot, SkillFolder, TextFile, text_files
from harness_check.rules.policy import BODY_LIMIT, EFFORTS, CONTRACT_LABELS, GOAL_LIMIT, HEURISTIC_LIMIT, SKILL_SECTIONS
from harness_check.rules.sections import check_rule_forms, split_sections
from harness_check.rules.specs import check_specs

# A Contract paragraph starts with its label, then a comma or colon; labels are matched in the order written.
CONTRACT_LABEL = re.compile("(" + "|".join(map(re.escape, CONTRACT_LABELS)) + ")[,:]")
from harness_check.rules.text import line_of, list_items, parse_frontmatter


def check_skills(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    for skill in snapshot.skills:
        yield from _check_skill(skill, snapshot.agent_names)


def _check_skill(skill: SkillFolder, agents: Sequence[str]) -> Iterator[Finding]:
    if skill.skill_md is None:
        yield error(skill.path, 1, "missing SKILL.md")
        return
    skill_md = skill.skill_md
    yield from _check_frontmatter(skill, skill_md)
    yield from _check_links(skill, skill_md)
    yield from _check_names(skill)
    yield from check_specs(skill.assets)
    for file in (skill_md, *text_files(skill.references)):
        yield from _check_delegation_effort(file, agents)
    yield from _check_no_own_diagram_link(skill, skill_md)
    yield from _check_sections(skill_md)


def _check_sections(skill_md: TextFile) -> Iterator[Finding]:
    """Every SKILL.md holds the six sections, in order, each in its form."""
    body = parse_frontmatter(skill_md).body
    offset = len(skill_md.lines) - len(body)
    findings: List[Finding] = []
    sections = split_sections(skill_md.path, body, offset, SKILL_SECTIONS, findings)
    yield from findings
    if sections is None:
        return
    start, goal = sections["Goal"]
    if sum(1 for line in goal if line.strip()) > GOAL_LIMIT:
        yield error(skill_md.path, offset + start, f"Goal is longer than {GOAL_LIMIT} lines")
    start, heuristics = sections["Heuristics"]
    if len(list(list_items(heuristics))) > HEURISTIC_LIMIT:
        yield error(skill_md.path, offset + start, f"at most {HEURISTIC_LIMIT} heuristics; move the rest to references/")
    start, contract = sections["Contract"]
    labels = [match.group(1) for match in map(CONTRACT_LABEL.match, contract) if match]
    if [label for label in labels if label != "Scope"] != ["Inputs", "Output", "User gates"] or (
            "Scope" in labels and labels.index("Scope") != 1):
        yield error(skill_md.path, offset + start,
                    "Contract has paragraphs Inputs, an optional Scope, Output and User gates, in that order")
    yield from check_rule_forms(skill_md.path, offset, sections)


def _check_frontmatter(skill: SkillFolder, skill_md: TextFile) -> Iterator[Finding]:
    frontmatter = parse_frontmatter(skill_md)
    if frontmatter.problem:
        yield error(skill_md.path, 1, frontmatter.problem)
    fields = frontmatter.fields
    if fields.get("name") != skill.name:
        yield error(skill_md.path, 2, f"name must be {skill.name}")
    if fields.get("disable-model-invocation") != "true":
        yield error(skill_md.path, 1, "frontmatter must set disable-model-invocation: true")
    if fields.get("effort") not in EFFORTS:
        yield error(skill_md.path, 1, f"frontmatter must set effort to one of {', '.join(sorted(EFFORTS))}")
    if len(frontmatter.body) > BODY_LIMIT:
        yield error(skill_md.path, frontmatter.line_count + BODY_LIMIT + 1,
                    f"SKILL.md body is {len(frontmatter.body)} lines; the limit is {BODY_LIMIT}")


def _check_links(skill: SkillFolder, skill_md: TextFile) -> Iterator[Finding]:
    linked = set(re.findall(r"\b((?:references|assets)/[a-z0-9-]+(?:\.[a-z]+)+)\b", skill_md.text))
    present = {f"references/{name}" for name in skill.references} | {f"assets/{name}" for name in skill.assets}
    for link in sorted(linked - present):
        yield error(skill_md.path, line_of(skill_md.text, link), f"links {link}, which does not exist")
    for file in sorted(present - linked):
        yield error(f"{skill.path}/{file}", 1, "not linked from SKILL.md")


def _check_names(skill: SkillFolder) -> Iterator[Finding]:
    for name in sorted(skill.references):
        if re.search(r"-(guide|template)\.md$", name):
            yield error(f"{skill.path}/references/{name}", 1,
                        "name a reference by its topic, without a -guide or -template suffix")
    for name in sorted(skill.assets):
        if not re.fullmatch(r"[a-z0-9-]+\.schema\.json", name):
            yield error(f"{skill.path}/assets/{name}", 1,
                        "an output format is a JSON Schema named <artifact>.schema.json")


def _check_delegation_effort(file: TextFile, agents: Sequence[str]) -> Iterator[Finding]:
    """Every step that delegates to a sub-agent names its effort."""
    if not agents:
        return
    names = "|".join(map(re.escape, agents))
    delegation = re.compile(
        rf"\b(?:[Ss]end ({names}) one task|one ({names}) task|instance of ({names})|[Dd]elegate only to ({names}))\b")
    for number, item in list_items(file.lines):
        if delegation.search(item) and "effort" not in item:
            yield error(file.path, number, "a step that delegates to a sub-agent must name its effort")


def _check_no_own_diagram_link(skill: SkillFolder, skill_md: TextFile) -> Iterator[Finding]:
    own = f"docs/skills/{skill.name}/"
    for file in (skill_md, *text_files(skill.references), *text_files(skill.assets)):
        if own in file.text:
            yield error(file.path, line_of(file.text, own), "skills never link to their diagrams")
