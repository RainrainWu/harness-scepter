"""The dependency rule for scripts/harness/: Clean Architecture's four rings, imports pointing inward.

entities hold the model and the rules, use_cases run them through ports, adapters implement those
ports, and entrypoints parse arguments and wire everything together. A layer imports only its own
ring and the ones inside it; only adapters import third-party packages, except Pydantic, which every
ring's models are built on, and imports are absolute.
"""

import ast
import sys
from collections.abc import Iterator

from harness.entities.findings import Finding, error
from harness.entities.model import RepositorySnapshot

PACKAGE = "scripts/harness/"
LAYERS = ("entities", "use_cases", "adapters", "entrypoints")
THIRD_PARTY_LAYER = "adapters"
EVERY_LAYER_PACKAGES = frozenset({"pydantic"})


def check_layers(snapshot: RepositorySnapshot) -> Iterator[Finding]:
    for file in snapshot.tracked_text_files:
        relative = file.path.removeprefix(PACKAGE)
        layer = relative.split("/", 1)[0]
        if relative == file.path or not file.path.endswith(".py") or layer not in LAYERS:
            continue
        try:
            tree = ast.parse(file.text)
        except SyntaxError as failure:
            yield error(file.path, failure.lineno or 1, "not valid Python")
            continue
        for line, module, relative_import in _imports(tree):
            if relative_import:
                yield error(file.path, line, "imports relatively; write harness.<layer>.<module>")
                continue
            top, _, rest = module.partition(".")
            target = rest.split(".", 1)[0]
            if top == "harness" and target in LAYERS and LAYERS.index(target) > LAYERS.index(layer):
                yield error(
                    file.path, line, f"{layer} imports harness.{target}, an outer layer; dependencies point inward"
                )
            elif (
                top != "harness"
                and top not in sys.stdlib_module_names
                and top not in EVERY_LAYER_PACKAGES
                and layer != THIRD_PARTY_LAYER
            ):
                yield error(file.path, line, f"imports {top}, a third-party package; only {THIRD_PARTY_LAYER}/ may")


def _imports(tree: ast.AST) -> Iterator[tuple[int, str, bool]]:
    """Each import's line, module, and whether it is relative."""
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield node.lineno, alias.name, False
        elif isinstance(node, ast.ImportFrom):
            yield node.lineno, node.module or "", node.level > 0
