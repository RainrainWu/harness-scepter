"""Rules for output specs, the JSON Schemas under a skill's or an agent's assets/."""

import json
import re
from typing import Iterator

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError

from harness.domain.findings import Finding, error
from harness.domain.model import FolderFiles
from harness.domain.policy import SPEC_DIALECT
from harness.rules.text import line_of

SPEC_NAME = re.compile(r"[a-z0-9-]+\.schema\.json")


def check_specs(folder: str, assets: FolderFiles, named_by: str) -> Iterator[Finding]:
    """Every asset is an output spec named <named_by>.schema.json, and a valid JSON Schema.

    Each spec also declares its dialect, title and object type, and titles what it renders.
    """
    for name in sorted(assets):
        if not SPEC_NAME.fullmatch(name):
            yield error(f"{folder}/assets/{name}", 1, f"an output format is a JSON Schema named <{named_by}>.schema.json")
    for name, file in sorted(assets.items()):
        if file is None or not SPEC_NAME.fullmatch(name):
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
        try:
            Draft202012Validator.check_schema(spec)
        except SchemaError as failure:
            place = failure.json_path if failure.path else "the top level"
            yield error(file.path, 1, f"not a valid JSON Schema at {place}: {failure.message}")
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


def _untitled(schema: object) -> Iterator[str]:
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


def _has_nested_title(node: object) -> bool:
    if isinstance(node, dict):
        if isinstance(node.get("title"), str):
            return True
        return any(_has_nested_title(value) for key, value in node.items() if key not in ("examples", "enum", "const"))
    if isinstance(node, list):
        return any(_has_nested_title(item) for item in node)
    return False
