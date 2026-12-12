"""Rules for skills/<name>/: frontmatter, length, links, file names, output specs, effort, diagram links."""

import json
import re
from typing import Iterator

from ..domain.findings import Finding, error
from ..domain.model import RepositorySnapshot, SkillFolder, TextFile
from .policy import BODY_LIMIT, EFFORTS, SPEC_DIALECT
from .text import line_of, list_items, parse_frontmatter


def check_skills(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    for skill in snapshot.skills:
        yield from _check_skill(skill, snapshot.agent_names)


def _check_skill(skill: SkillFolder, agents) -> Iterator[Finding]:
    if skill.skill_md is None:
        yield error(skill.path, 1, "missing SKILL.md")
        return
    skill_md = skill.skill_md
    yield from _check_frontmatter(skill, skill_md)
    yield from _check_links(skill, skill_md)
    yield from _check_names(skill)
    yield from _check_specs(skill)
    for file in (skill_md, *_sorted(skill.references)):
        yield from _check_delegation_effort(file, agents)
    yield from _check_no_own_diagram_link(skill, skill_md)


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


def _check_specs(skill: SkillFolder) -> Iterator[Finding]:
    """Every output spec parses as JSON and declares its schema, title and object type."""
    for name, file in sorted(skill.assets.items()):
        if file is None or not name.endswith(".schema.json"):
            continue
        try:
            spec = json.loads(file.text)
        except json.JSONDecodeError as problem:
            yield error(file.path, problem.lineno, f"not valid JSON: {problem.msg}")
            continue
        if not isinstance(spec, dict):
            yield error(file.path, 1, "a spec must be a JSON object")
            continue
        if spec.get("$schema") != SPEC_DIALECT:
            yield error(file.path, 1, f"$schema must be {SPEC_DIALECT}")
        if not spec.get("title"):
            yield error(file.path, 1, "a spec needs a title")
        if spec.get("type") != "object":
            yield error(file.path, 1, "a spec's top level must have type object")


def _check_delegation_effort(file: TextFile, agents) -> Iterator[Finding]:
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
    markdown = [skill_md, *_sorted(skill.references),
                *[file for _, file in sorted(skill.assets.items()) if file is not None]]
    for file in markdown:
        if own in file.text:
            yield error(file.path, line_of(file.text, own), "skills never link to their diagrams")


def _sorted(files):
    return [files[name] for name in sorted(files)]
