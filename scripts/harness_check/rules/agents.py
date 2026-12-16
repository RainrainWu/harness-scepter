"""Rules for agents/<name>/: frontmatter, length, sections, modes, reference and asset links, output specs and isolation."""

import re
from typing import Dict, Iterator, List, Optional, Pattern, Sequence, Tuple

from harness_check.domain.findings import Finding, error
from harness_check.domain.model import AgentFolder, RepositorySnapshot, TextFile, text_files
from harness_check.rules.policy import (AGENT_EFFORT, AGENT_LINK_PREFIX, AGENT_MEMORY, AGENT_MODEL, AGENT_SECTIONS,
                                       BODY_LIMIT, REFERENCE_TYPES)
from harness_check.rules.sections import check_rule_forms, split_sections
from harness_check.rules.specs import check_specs
from harness_check.rules.text import line_of, parse_frontmatter


def check_agents(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    for agent in snapshot.agents:
        others = [name for name in snapshot.agent_names if name != agent.name]
        yield from _check_agent(agent, _forbidden_names(others + list(snapshot.skill_names), snapshot.bot_names))


def _forbidden_names(lowercase_names: Sequence[str], bot_names: Sequence[str]) -> Optional[Pattern[str]]:
    """Skill and agent names as written; bot names in any case, since prose capitalizes them or not."""
    alternatives = [re.escape(name) for name in lowercase_names]
    alternatives += [f"(?i:{re.escape(name)})" for name in bot_names]
    if not alternatives:
        return None
    return re.compile(r"(?<![\w-])(" + "|".join(alternatives) + r")(?![\w-])")


def _check_agent(agent: AgentFolder, forbidden_names: Optional[Pattern[str]]) -> Iterator[Finding]:
    if agent.definition is None:
        yield error(agent.path, 1, f"missing {agent.name}.md")
        return
    definition = agent.definition
    frontmatter = parse_frontmatter(definition)
    if frontmatter.problem:
        yield error(definition.path, 1, frontmatter.problem)
    fields = frontmatter.fields
    if fields.get("name") != agent.name:
        yield error(definition.path, 2, f"name must be {agent.name}")
    elif not re.fullmatch(r"[a-z]+(-[a-z]+)*", fields["name"]):
        yield error(definition.path, 2, "name uses lowercase letters and hyphens only")
    if fields.get("model") != AGENT_MODEL:
        yield error(definition.path, 1, f"frontmatter must set model: {AGENT_MODEL}")
    if fields.get("effort") != AGENT_EFFORT:
        yield error(definition.path, 1, f"frontmatter must set effort: {AGENT_EFFORT}")
    if "memory" in fields and fields["memory"] != AGENT_MEMORY:
        yield error(definition.path, 1, f"sub-agent memory, when used, is memory: {AGENT_MEMORY}")
    if len(frontmatter.body) > BODY_LIMIT:
        yield error(definition.path, frontmatter.line_count + BODY_LIMIT + 1,
                    f"agent definition body is {len(frontmatter.body)} lines; the limit is {BODY_LIMIT}")

    yield from _check_sections(agent, definition, frontmatter.body)

    reference_prefix = f"{AGENT_LINK_PREFIX}{agent.name}/references/"
    linked = set(re.findall(re.escape(reference_prefix) + r"([a-z0-9_-]+\.md)", definition.text))
    for name in sorted(linked - set(agent.references)):
        yield error(definition.path, line_of(definition.text, name), f"links references/{name}, which does not exist")
    for name in sorted(set(agent.references) - linked):
        yield error(f"{agent.path}/references/{name}", 1, f"not linked from the definition as {reference_prefix}{name}")

    asset_prefix = f"{AGENT_LINK_PREFIX}{agent.name}/assets/"
    linked_assets = set(re.findall(re.escape(asset_prefix) + r"([a-z0-9-]+(?:\.[a-z]+)+)", definition.text))
    for name in sorted(linked_assets - set(agent.assets)):
        yield error(definition.path, line_of(definition.text, name), f"links assets/{name}, which does not exist")
    for name in sorted(set(agent.assets) - linked_assets):
        yield error(f"{agent.path}/assets/{name}", 1, f"not linked from the definition as {asset_prefix}{name}")
    for name in sorted(agent.assets):
        if not re.fullmatch(r"[a-z0-9-]+\.schema\.json", name):
            yield error(f"{agent.path}/assets/{name}", 1, "an output format is a JSON Schema named <mode>.schema.json")
    yield from check_specs(agent.assets)
    for name in sorted(agent.references):
        yield from _check_reference_type(f"{agent.path}/references/{name}", name, agent.references[name])

    if forbidden_names is not None:
        for file in (definition, *text_files(agent.references), *text_files(agent.assets)):
            for number, line in enumerate(file.lines, 1):
                for match in forbidden_names.finditer(line):
                    yield error(file.path, number,
                                f"names {match.group(1)}; sub-agent files never name a bot, skill or other agent")


REFERENCE_NAME = re.compile("(" + "|".join(reference_type.lower() for reference_type in REFERENCE_TYPES)
                            + r")__[a-z0-9-]+\.md")
MODE_ITEM = re.compile(r"- ([A-Z][a-z]+(?: [a-z]+)*): ")


def _check_sections(agent: AgentFolder, definition: TextFile, body: Tuple[str, ...]) -> Iterator[Finding]:
    """The six sections in order, rules in their forms, and one <mode>.schema.json per mode in Responsibilities."""
    offset = len(definition.lines) - len(body)
    findings: List[Finding] = []
    sections = split_sections(definition.path, body, offset, AGENT_SECTIONS, findings)
    yield from findings
    if sections is None:
        return
    yield from check_rule_forms(definition.path, offset, sections)
    start, responsibilities = sections["Responsibilities"]
    modes: Dict[str, int] = {}
    for number, line in enumerate(responsibilities, 1):
        match = MODE_ITEM.match(line)
        if match:
            modes[match.group(1).lower().replace(" ", "-")] = offset + start + number
    for mode, mode_line in modes.items():
        if f"{mode}.schema.json" not in agent.assets:
            yield error(definition.path, mode_line, f"mode {mode} needs assets/{mode}.schema.json")
    for name in sorted(agent.assets):
        asset_mode = name.removesuffix(".schema.json")
        if asset_mode != name and asset_mode not in modes:
            yield error(f"{agent.path}/assets/{name}", 1,
                        f'no mode {asset_mode}: list it in Responsibilities as "- {asset_mode.capitalize()}: …"')


def _check_reference_type(path: str, name: str, reference: Optional[TextFile]) -> Iterator[Finding]:
    """A reference's name starts with its type; only Criteria uses tables, and Method lists ordered steps."""
    match = REFERENCE_NAME.fullmatch(name)
    if match is None:
        yield error(path, 1, "name a reference <type>__<topic>.md, where type is "
                             + ", ".join(reference_type.lower() for reference_type in REFERENCE_TYPES))
        return
    if reference is None:
        yield error(path, 1, "a reference must be UTF-8 text")
        return
    reference_type = match.group(1).capitalize()
    lines = reference.lines
    tables = [number for number, line in enumerate(lines, 1) if line.lstrip().startswith("|")]
    if reference_type == "Criteria" and not tables:
        yield error(path, 1, "a Criteria reference judges with a table")
    if reference_type != "Criteria" and tables:
        yield error(path, tables[0], f"only a Criteria reference uses tables; this one is {reference_type}")
    if reference_type == "Method" and not any(re.match(r"\d+\. ", line) for line in lines):
        yield error(path, 1, "a Method reference lists ordered steps")
