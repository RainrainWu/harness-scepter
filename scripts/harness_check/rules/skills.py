"""Rules for skills/<name>/: frontmatter, length, sections, links, file names, output specs, effort, diagram links."""

import json
import re
from typing import Iterator

from harness_check.domain.findings import Finding, error
from harness_check.domain.model import RepositorySnapshot, SkillFolder, TextFile
from harness_check.rules.policy import BODY_LIMIT, EFFORTS, CONTRACT_LABELS, GOAL_LIMIT, HEURISTIC_LIMIT, SKILL_SECTIONS, SPEC_DIALECT
from harness_check.rules.text import line_of, list_items, parse_frontmatter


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
    yield from _check_sections(skill_md)


def _check_sections(skill_md: TextFile) -> Iterator[Finding]:
    """A SKILL.md that opts into the six sections (it has ## Goal) follows them exactly."""
    body = parse_frontmatter(skill_md).body
    offset = len(skill_md.lines) - len(body)
    headings = [(number, line[3:].strip()) for number, line in enumerate(body, 1) if line.startswith("## ")]
    if "Goal" not in [name for _, name in headings]:
        return
    names = tuple(name for _, name in headings)
    if names != SKILL_SECTIONS:
        yield error(skill_md.path, offset + 1, f"sections must be {', '.join(SKILL_SECTIONS)} in that order; "
                                               f"found {', '.join(names)}")
        return
    bounds = [number for number, _ in headings] + [len(body) + 1]
    sections = {name: (start, body[start:end - 1]) for (start, name), end in zip(headings, bounds[1:])}
    start, goal = sections["Goal"]
    if sum(1 for line in goal if line.strip()) > GOAL_LIMIT:
        yield error(skill_md.path, offset + start, f"Goal is longer than {GOAL_LIMIT} lines")
    start, invariants = sections["Invariants"]
    if not list(list_items(invariants)):
        yield error(skill_md.path, offset + start, 'Invariants needs at least one "Never …, because …" rule')
    for number, item in list_items(invariants):
        if not (item.startswith("- Never ") and " because " in item):
            yield error(skill_md.path, offset + start + number, "an invariant reads \"Never …, because …\"")
    start, heuristics = sections["Heuristics"]
    items = list(list_items(heuristics))
    if len(items) > HEURISTIC_LIMIT:
        yield error(skill_md.path, offset + start, f"at most {HEURISTIC_LIMIT} heuristics; move the rest to references/")
    prose = " ".join(line.strip() for line in heuristics if line.strip())
    if not items and not (prose.startswith("None of its own:") and "references/" in prose):
        yield error(skill_md.path, offset + start,
                    'with no heuristics, write "None of its own:" and name the reference that holds the judgment')
    start, contract = sections["Contract"]
    labels = [label for label in CONTRACT_LABELS
              for line in contract if line.startswith(label) and line[len(label)] in ",:"]
    if [label for label in labels if label != "Scope"] != ["Inputs", "Output", "User gates"] or (
            "Scope" in labels and labels.index("Scope") != 1):
        yield error(skill_md.path, offset + start,
                    "Contract has paragraphs Inputs, an optional Scope, Output and User gates, in that order")
    start, heuristics = sections["Heuristics"]
    for number, item in items:
        if not (item.startswith("- Prefer ") and " unless " in item):
            yield error(skill_md.path, offset + start + number, "a heuristic reads \"Prefer …, unless …\"")
    for name, (start, lines) in sections.items():
        if name == "Heuristics":
            continue
        for number, item in list_items(lines):
            if " prefer " in f" {item.lower()}" and " unless " in item:
                yield error(skill_md.path, offset + start + number, "a \"prefer … unless\" rule belongs under Heuristics")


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
        if "x-render" in spec and _has_nested_title(spec.get("properties", {})):
            nested = file.text.find('"title"', file.text.find('"properties"'))
            yield error(file.path, file.text.count("\n", 0, max(nested, 0)) + 1,
                        "a spec with x-render renders by its template; drop the unused property titles")
        for name in sorted(set(_untitled(spec))):
            yield error(file.path, line_of(file.text, f'"{name}":'),
                        f"property {name} renders by its title, so it needs one (or the spec needs x-render)")


def _untitled(schema) -> Iterator[str]:
    """Names of properties rendered by default, so by their title, that have none."""
    if not isinstance(schema, dict) or "x-render" in schema:
        return
    branches = schema.get("oneOf", [])
    if branches and all(isinstance(branch, dict) and "x-render" in branch for branch in branches):
        return
    for name, child in schema.get("properties", {}).items():
        if isinstance(child, dict) and not isinstance(child.get("title"), str):
            yield name
        yield from _untitled(child)
    if isinstance(schema.get("items"), dict):
        yield from _untitled(schema["items"])
    for branch in schema.get("oneOf", []) + schema.get("anyOf", []) + schema.get("allOf", []):
        yield from _untitled(branch)


def _has_nested_title(node) -> bool:
    if isinstance(node, dict):
        if isinstance(node.get("title"), str):
            return True
        return any(_has_nested_title(value) for key, value in node.items() if key not in ("examples", "enum", "const"))
    if isinstance(node, list):
        return any(_has_nested_title(item) for item in node)
    return False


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
