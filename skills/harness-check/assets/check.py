#!/usr/bin/env python3
"""Check harness-scepter against the structural rules in its CLAUDE.md.

Usage: python3 skills/harness-check/assets/check.py [--root <path to harness-scepter>]
Without --root, the repository is found from this file's own location, following symlinks.
Prints one line per violation as path:line: message, and exits 1 when any is found.
"""

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BODY_LIMIT = 65
SOUL_LIMIT = 100
SOUL_SECTIONS = ["Scope", "Peer", "Initiative", "Delivery", "Iteration"]
EFFORTS = {"low", "medium", "high", "xhigh", "max"}
AGENT_MODEL = "claude-opus-5-5"
AGENT_EFFORT = "high"
AGENT_LINK_PREFIX = "/Users/rainwu/.claude-work/agents/"

violations = []


def report(path, line, message):
    violations.append(f"{path.relative_to(ROOT)}:{line}: {message}")


def split_frontmatter(path):
    """Return (fields, frontmatter line count, body lines) for a file that starts with ---."""
    lines = path.read_text(encoding="utf-8").split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    if not lines or lines[0] != "---":
        report(path, 1, "missing frontmatter")
        return {}, 0, lines
    try:
        end = lines.index("---", 1)
    except ValueError:
        report(path, 1, "frontmatter is not closed")
        return {}, 0, lines
    fields = {}
    for line in lines[1:end]:
        match = re.match(r"^([A-Za-z-]+):\s*(.*)$", line)
        if match:
            fields[match.group(1)] = match.group(2).strip().strip('"')
    return fields, end + 1, lines[end + 1:]


def check_body_limit(path, frontmatter_lines, body, kind):
    if len(body) > BODY_LIMIT:
        report(path, frontmatter_lines + BODY_LIMIT + 1,
               f"{kind} body is {len(body)} lines; the limit is {BODY_LIMIT}")


def names_in(directory):
    return sorted(p.name for p in (ROOT / directory).iterdir() if p.is_dir() and not p.name.startswith("_"))


def check_skill(skill_dir):
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        report(skill_dir, 1, "missing SKILL.md")
        return
    fields, frontmatter_lines, body = split_frontmatter(skill_md)
    if fields.get("name") != skill_dir.name:
        report(skill_md, 2, f"name must be {skill_dir.name}")
    if fields.get("disable-model-invocation") != "true":
        report(skill_md, 1, "frontmatter must set disable-model-invocation: true")
    if fields.get("effort") not in EFFORTS:
        report(skill_md, 1, f"frontmatter must set effort to one of {', '.join(sorted(EFFORTS))}")
    check_body_limit(skill_md, frontmatter_lines, body, "SKILL.md")

    text = skill_md.read_text(encoding="utf-8")
    linked = set(re.findall(r"\b((?:references|assets)/[a-z0-9-]+\.[a-z]+)\b", text))
    present = {f"{p.parent.name}/{p.name}" for folder in ("references", "assets")
               for p in (skill_dir / folder).glob("*") if p.is_file()}
    for link in sorted(linked - present):
        report(skill_md, line_of(text, link), f"links {link}, which does not exist")
    for file in sorted(present - linked):
        report(skill_dir / file, 1, "not linked from SKILL.md")

    for reference in (skill_dir / "references").glob("*.md"):
        if re.search(r"-(guide|template)\.md$", reference.name):
            report(reference, 1, "name a reference by its topic, without a -guide or -template suffix")
    for asset in (skill_dir / "assets").glob("*.md"):
        if not asset.name.endswith("-template.md"):
            report(asset, 1, "name a Markdown asset <artifact>-template.md")


def check_agent(agent_dir, agents, skills, bots):
    definition = agent_dir / f"{agent_dir.name}.md"
    if not definition.exists():
        report(agent_dir, 1, f"missing {agent_dir.name}.md")
        return
    fields, frontmatter_lines, body = split_frontmatter(definition)
    if fields.get("name") != agent_dir.name:
        report(definition, 2, f"name must be {agent_dir.name}")
    elif not re.fullmatch(r"[a-z]+(-[a-z]+)*", fields["name"]):
        report(definition, 2, "name uses lowercase letters and hyphens only")
    if fields.get("model") != AGENT_MODEL:
        report(definition, 1, f"frontmatter must set model: {AGENT_MODEL}")
    if fields.get("effort") != AGENT_EFFORT:
        report(definition, 1, f"frontmatter must set effort: {AGENT_EFFORT}")
    check_body_limit(definition, frontmatter_lines, body, "agent definition")

    text = definition.read_text(encoding="utf-8")
    prefix = re.escape(f"{AGENT_LINK_PREFIX}{agent_dir.name}/references/")
    linked = set(re.findall(prefix + r"([a-z0-9-]+\.md)", text))
    present = {p.name for p in (agent_dir / "references").glob("*.md")}
    for name in sorted(linked - present):
        report(definition, line_of(text, name), f"links references/{name}, which does not exist")
    for name in sorted(present - linked):
        report(agent_dir / "references" / name, 1,
               "not linked from the definition by its expanded absolute path")

    others = [a for a in agents if a != agent_dir.name] + skills + bots
    pattern = re.compile(r"(?<![\w-])(" + "|".join(map(re.escape, others)) + r")(?![\w-])")
    for file in [definition, *sorted((agent_dir / "references").glob("*.md"))]:
        for number, line in enumerate(file.read_text(encoding="utf-8").split("\n"), 1):
            for match in pattern.finditer(line):
                report(file, number, f"names {match.group(1)}; sub-agent files never name a bot, skill or other agent")


def check_soul(soul):
    lines = soul.read_text(encoding="utf-8").split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    if len(lines) >= SOUL_LIMIT:
        report(soul, SOUL_LIMIT, f"SOUL.md is {len(lines)} lines; keep it under {SOUL_LIMIT}")
    headings = [line[3:].strip() for line in lines if line.startswith("## ")]
    if headings != SOUL_SECTIONS:
        report(soul, 1, f"sections must be {', '.join(SOUL_SECTIONS)} in that order; found {', '.join(headings) or 'none'}")


def line_of(text, needle):
    index = text.find(needle)
    return text.count("\n", 0, index) + 1 if index >= 0 else 1


def main():
    global ROOT
    parser = argparse.ArgumentParser(description="Check harness-scepter against its CLAUDE.md rules.")
    parser.add_argument("--root", type=Path, help="path to harness-scepter")
    args = parser.parse_args()
    if args.root:
        ROOT = args.root.resolve()
    if not (ROOT / "CLAUDE.md").exists() or not (ROOT / "skills").is_dir():
        print(f"{ROOT} is not harness-scepter: no CLAUDE.md or skills/ there.", file=sys.stderr)
        return 2
    skills = names_in("skills")
    agents = names_in("agents")
    bots = [name.capitalize() for name in names_in("bots")]
    for name in skills:
        check_skill(ROOT / "skills" / name)
    for name in agents:
        check_agent(ROOT / "agents" / name, agents, skills, bots)
    for name in names_in("bots"):
        soul = ROOT / "bots" / name / "SOUL.md"
        if soul.exists():
            check_soul(soul)
        else:
            report(ROOT / "bots" / name, 1, "missing SOUL.md")
    for line in violations:
        print(line)
    if violations:
        print(f"{len(violations)} violation(s).", file=sys.stderr)
        return 1
    print(f"OK: {len(skills)} skills, {len(agents)} agents, {len(bots)} bots checked.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
