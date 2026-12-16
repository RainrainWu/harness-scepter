"""Rules for agents/<name>/: frontmatter, length, reference and asset links, output specs and isolation."""

import re
from typing import Iterator

from harness_check.domain.findings import Finding, error
from harness_check.domain.model import AgentFolder, RepositorySnapshot
from harness_check.rules.policy import AGENT_EFFORT, AGENT_LINK_PREFIX, AGENT_MEMORY, AGENT_MODEL, BODY_LIMIT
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

    if forbidden_names:
        pattern = re.compile(r"(?<![\w-])(" + "|".join(map(re.escape, forbidden_names)) + r")(?![\w-])")
        for file in [definition, *[agent.references[name] for name in sorted(agent.references)]]:
            for number, line in enumerate(file.lines, 1):
                for match in pattern.finditer(line):
                    yield error(file.path, number,
                                f"names {match.group(1)}; sub-agent files never name a bot, skill or other agent")
