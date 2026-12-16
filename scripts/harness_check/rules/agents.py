"""Rules for agents/<name>/: frontmatter, length, sections, modes, reference and asset links, output specs and isolation."""

import re
from typing import Iterator

from harness_check.domain.findings import Finding, error
from harness_check.domain.model import AgentFolder, RepositorySnapshot
from harness_check.rules.policy import AGENT_EFFORT, AGENT_LINK_PREFIX, AGENT_SECTIONS, REFERENCE_TYPES, AGENT_MEMORY, AGENT_MODEL, BODY_LIMIT
from harness_check.rules.sections import check_rule_forms, split_sections
from harness_check.rules.specs import check_specs
from harness_check.rules.text import line_of, parse_frontmatter


def check_agents(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    for agent in snapshot.agents:
        others = [name for name in snapshot.agent_names if name != agent.name]
        yield from _check_agent(agent, others + list(snapshot.skill_names) + list(snapshot.bot_names))


def _check_agent(agent: AgentFolder, forbidden_names) -> Iterator[Finding]:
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
    linked = set(re.findall(re.escape(reference_prefix) + r"([a-z0-9-]+\.md)", definition.text))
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
        yield from _check_reference_type(agent.references[name])

    if forbidden_names:
        pattern = re.compile(r"(?<![\w-])(" + "|".join(map(re.escape, forbidden_names)) + r")(?![\w-])")
        for file in [definition, *[agent.references[name] for name in sorted(agent.references)]]:
            for number, line in enumerate(file.lines, 1):
                for match in pattern.finditer(line):
                    yield error(file.path, number,
                                f"names {match.group(1)}; sub-agent files never name a bot, skill or other agent")


MODE_ITEM = re.compile(r"- ([A-Z][a-z]+(?: [a-z]+)*): ")


def _check_sections(agent: AgentFolder, definition, body) -> Iterator[Finding]:
    """The six sections in order, rules in their forms, and one <mode>.schema.json per mode in Responsibilities."""
    offset = len(definition.lines) - len(body)
    findings = []
    sections = split_sections(definition.path, body, offset, AGENT_SECTIONS, findings)
    yield from findings
    if sections is None:
        return
    yield from check_rule_forms(definition.path, offset, sections)
    start, responsibilities = sections["Responsibilities"]
    modes = {}
    for number, line in enumerate(responsibilities, 1):
        match = MODE_ITEM.match(line)
        if match:
            modes[match.group(1).lower().replace(" ", "-")] = offset + start + number
    for mode, line in modes.items():
        if f"{mode}.schema.json" not in agent.assets:
            yield error(definition.path, line, f"mode {mode} needs assets/{mode}.schema.json")
    for name in sorted(agent.assets):
        mode = name[:-len(".schema.json")] if name.endswith(".schema.json") else None
        if mode and mode not in modes:
            yield error(f"{agent.path}/assets/{name}", 1,
                        f'no mode {mode}: list it in Responsibilities as "- {mode.capitalize()}: …"')


def _check_reference_type(reference) -> Iterator[Finding]:
    """A reference names its type under its title; only Criteria uses tables, and Method lists ordered steps."""
    lines = reference.lines
    first = next(((number, line) for number, line in enumerate(lines[1:], 2) if line.strip()), (2, ""))
    match = re.fullmatch(r"Type: (\w+)", first[1].strip())
    if not match or match.group(1) not in REFERENCE_TYPES:
        yield error(reference.path, first[0],
                    f"the line under the title names the type: {', '.join(f'Type: {reference_type}' for reference_type in REFERENCE_TYPES)}")
        return
    reference_type = match.group(1)
    tables = [number for number, line in enumerate(lines, 1) if line.lstrip().startswith("|")]
    if reference_type == "Criteria" and not tables:
        yield error(reference.path, first[0], "a Criteria reference judges with a table")
    if reference_type != "Criteria" and tables:
        yield error(reference.path, tables[0], f"only a Criteria reference uses tables; this one is {reference_type}")
    if reference_type == "Method" and not any(re.match(r"\d+\. ", line) for line in lines):
        yield error(reference.path, first[0], "a Method reference lists ordered steps")
