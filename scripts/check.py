#!/usr/bin/env python3
"""Check harness-scepter against every rule in its CLAUDE.md that a tool can decide.

Usage, from the repository root: python3 scripts/check.py [--base <git ref>]
Prints one line per violation as path:line: message, and exits 1 when any is found.
With --base, also warns about skills whose SKILL.md changed since that ref while their diagrams
did not. Warnings never fail the run.
Set HARNESS_DENY_LIST to a file of work-content terms (one per line, # for comments) kept outside
this repository to scan for them; without it, the scan is skipped with a notice.
The rules this script cannot decide still rest on CLAUDE.md.
"""

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BODY_LIMIT = 65
SOUL_LIMIT = 100
SOUL_SECTIONS = ["Scope", "Peer", "Initiative", "Delivery", "Iteration"]
EFFORTS = {"low", "medium", "high", "xhigh", "max"}
AGENT_MODEL = "claude-opus-5-5"
AGENT_EFFORT = "high"
AGENT_LINK_PREFIX = "/Users/rainwu/.claude-work/agents/"
HOOK_DIRECTORIES = [".githooks", ".husky", ".git-hooks"]
SCANNED_SUFFIXES = {".md", ".json", ".py", ".sh", ".yml", ".yaml", ".txt"}

violations = []
warnings = []


def report(path, line, message):
    violations.append(f"{path.relative_to(ROOT)}:{line}: {message}")


def read_lines(path):
    lines = path.read_text(encoding="utf-8").split("\n")
    return lines[:-1] if lines and lines[-1] == "" else lines


def split_frontmatter(path):
    """Return (fields, frontmatter line count, body lines) for a file that starts with ---."""
    lines = read_lines(path)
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


def line_of(text, needle):
    index = text.find(needle)
    return text.count("\n", 0, index) + 1 if index >= 0 else 1


def list_items(lines):
    """Yield (first line number, text) for each list item, joining its wrapped continuation lines."""
    start, parts = None, []
    for number, line in enumerate(lines, 1):
        if re.match(r"^\s*(\d+\.|-) ", line):
            if parts:
                yield start, " ".join(parts)
            start, parts = number, [line.strip()]
        elif parts and line.startswith(" ") and line.strip():
            parts.append(line.strip())
        else:
            if parts:
                yield start, " ".join(parts)
            start, parts = None, []
    if parts:
        yield start, " ".join(parts)


def names_in(directory):
    return sorted(p.name for p in (ROOT / directory).iterdir() if p.is_dir() and not p.name.startswith("_"))


def check_body_limit(path, frontmatter_lines, body, kind):
    if len(body) > BODY_LIMIT:
        report(path, frontmatter_lines + BODY_LIMIT + 1,
               f"{kind} body is {len(body)} lines; the limit is {BODY_LIMIT}")


def check_delegation_effort(path, agents):
    """Every step that delegates to a sub-agent names its effort."""
    names = "|".join(map(re.escape, agents))
    delegation = re.compile(
        rf"\b(?:[Ss]end ({names}) one task|one ({names}) task|instance of ({names})|[Dd]elegate only to ({names}))\b")
    for number, item in list_items(read_lines(path)):
        if delegation.search(item) and "effort" not in item:
            report(path, number, "a step that delegates to a sub-agent must name its effort")


def check_skill(skill_dir, agents):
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

    for reference in (skill_dir / "references").glob("*"):
        if re.search(r"-(guide|template)\.md$", reference.name):
            report(reference, 1, "name a reference by its topic, without a -guide or -template suffix")
    for asset in (skill_dir / "assets").glob("*"):
        if asset.is_file() and not asset.name.endswith("-template.md"):
            report(asset, 1, "name an asset <artifact>-template.md")

    for file in [skill_md, *sorted((skill_dir / "references").glob("*.md"))]:
        check_delegation_effort(file, agents)
    for file in [skill_md, *sorted(skill_dir.glob("*/*.md"))]:
        content = file.read_text(encoding="utf-8")
        own = f"docs/skills/{skill_dir.name}/"
        if own in content:
            report(file, line_of(content, own), "skills never link to their diagrams")


def check_diagrams(skill, readme):
    folder = ROOT / "docs" / "skills" / skill
    sources = sorted(folder.glob("*.json")) if folder.is_dir() else []
    if not sources:
        report(ROOT / "skills" / skill / "SKILL.md", 1, f"no diagram: add docs/skills/{skill}/<mode>.json and .svg")
    for source in sources:
        if not source.with_suffix(".svg").exists():
            report(source, 1, "no exported .svg next to this diagram source")
        if f"docs/skills/{skill}/{source.stem}.svg" not in readme:
            report(ROOT / "README.md", 1, f"README does not show docs/skills/{skill}/{source.stem}.svg")
    for source in sources:
        text = source.read_text(encoding="utf-8")
        for name in sorted(set(re.findall(r"[a-z0-9][a-z0-9-]*\.md\b", text))):
            in_skill = any((ROOT / "skills" / skill).glob(f"*/{name}")) or (ROOT / "skills" / skill / name).exists()
            elsewhere = any(path.name == name for path in ROOT.glob(f"bots/*/{name}"))
            if not in_skill and not elsewhere:
                report(source, line_of(text, name), f"names {name}, which is not in skills/{skill}")
    for export in sorted(folder.glob("*.svg")) if folder.is_dir() else []:
        if not export.with_suffix(".json").exists():
            report(export, 1, "no .json source for this diagram")
    if f"skills/{skill}/SKILL.md" not in readme:
        report(ROOT / "README.md", 1, f"README's Skills section has no entry for {skill}")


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
    if "memory" in fields and fields["memory"] != "user":
        report(definition, 1, "sub-agent memory, when used, is memory: user")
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
        for number, line in enumerate(read_lines(file), 1):
            for match in pattern.finditer(line):
                report(file, number, f"names {match.group(1)}; sub-agent files never name a bot, skill or other agent")


def check_soul(soul):
    lines = read_lines(soul)
    if len(lines) >= SOUL_LIMIT:
        report(soul, SOUL_LIMIT, f"SOUL.md is {len(lines)} lines; keep it under {SOUL_LIMIT}")
    headings = [line[3:].strip() for line in lines if line.startswith("## ")]
    if headings != SOUL_SECTIONS:
        report(soul, 1, f"sections must be {', '.join(SOUL_SECTIONS)} in that order; found {', '.join(headings) or 'none'}")


def check_roster(skills, agents, bots):
    claude = ROOT / "CLAUDE.md"
    text = claude.read_text(encoding="utf-8")
    roster = text.split("## Roster", 1)[1].split("\n## ", 1)[0] if "## Roster" in text else ""
    for label, actual in (("Bots", bots), ("Skills", skills), ("Sub-agents", agents)):
        match = re.search(rf"- {label} \(created\):(.*?)(?=\n- |\Z)", roster, re.S)
        if not match:
            report(claude, line_of(text, "## Roster"), f"roster has no {label} line")
            continue
        listed = sorted(name.strip() for name in match.group(1).replace("\n", " ").split(",") if name.strip())
        if listed != sorted(actual):
            report(claude, line_of(text, f"- {label} (created)"),
                   f"{label} roster lists {', '.join(listed)}; the folders hold {', '.join(sorted(actual))}")


def check_diagrams_changed(base, skills):
    """Warn when a skill's SKILL.md changed since base while none of its diagrams did."""
    try:
        changed = subprocess.run(["git", "-C", str(ROOT), "diff", "--name-only", base],
                                 capture_output=True, text=True, check=True).stdout.split()
    except (OSError, subprocess.CalledProcessError) as error:
        report(ROOT, 1, f"cannot compare with {base}: {error}")
        return
    for skill in skills:
        if f"skills/{skill}/SKILL.md" in changed and not any(
                path.startswith(f"docs/skills/{skill}/") for path in changed):
            warnings.append(f"skills/{skill}/SKILL.md: changed since {base}, but no diagram under "
                            f"docs/skills/{skill}/ did; regenerate it if the process, inputs, gates, "
                            f"agents or outputs changed")


def check_work_content():
    """Fail on any term from the deny list named by HARNESS_DENY_LIST."""
    deny_file = os.environ.get("HARNESS_DENY_LIST")
    if not deny_file:
        warnings.append("work-content scan skipped: set HARNESS_DENY_LIST to a deny-list file outside "
                        "this repository")
        return
    deny_path = Path(deny_file).expanduser()
    if not deny_path.is_file():
        report(ROOT, 1, f"HARNESS_DENY_LIST points to {deny_path}, which is not a file")
        return
    if ROOT in deny_path.resolve().parents:
        report(ROOT, 1, "the deny list must live outside this repository")
        return
    terms = [line.strip() for line in deny_path.read_text(encoding="utf-8").split("\n")
             if line.strip() and not line.strip().startswith("#")]
    if not terms:
        return
    pattern = re.compile("|".join(re.escape(term) for term in terms), re.IGNORECASE)
    tracked = subprocess.run(["git", "-C", str(ROOT), "ls-files"], capture_output=True, text=True).stdout.split()
    for relative in tracked:
        path = ROOT / relative
        if path.suffix not in SCANNED_SUFFIXES or not path.is_file():
            continue
        for number, line in enumerate(read_lines(path), 1):
            if pattern.search(line):
                report(path, number, "contains a deny-listed work-content term")


def check_no_hooks():
    for name in HOOK_DIRECTORIES:
        if (ROOT / name).exists():
            report(ROOT / name, 1, "this repository ships no git hooks")


def main():
    parser = argparse.ArgumentParser(description="Check harness-scepter against its CLAUDE.md rules.")
    parser.add_argument("--base", help="git ref to compare against for diagram-change warnings")
    args = parser.parse_args()
    skills = names_in("skills")
    agents = names_in("agents")
    bot_folders = names_in("bots")
    bots = [name.capitalize() for name in bot_folders]
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for name in skills:
        check_skill(ROOT / "skills" / name, agents)
        check_diagrams(name, readme)
    for name in agents:
        check_agent(ROOT / "agents" / name, agents, skills, bots)
    for name in bot_folders:
        soul = ROOT / "bots" / name / "SOUL.md"
        if soul.exists():
            check_soul(soul)
        else:
            report(ROOT / "bots" / name, 1, "missing SOUL.md")
    check_roster(skills, agents, bots)
    check_no_hooks()
    if args.base:
        check_diagrams_changed(args.base, skills)
    check_work_content()
    for line in warnings:
        print(f"warning: {line}")
    for line in violations:
        print(line)
    if violations:
        print(f"{len(violations)} violation(s).", file=sys.stderr)
        return 1
    print(f"OK: {len(skills)} skills, {len(agents)} agents, {len(bots)} bots checked.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
