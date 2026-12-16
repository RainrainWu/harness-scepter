"""Reads a Markdown file once, the way the rules need it.

The frontmatter is parsed as YAML. The body is parsed as CommonMark with tables, so headings, list
items and tables inside code blocks are never mistaken for structure. Every line number is the
file's, counted from 1.
"""

from dataclasses import dataclass
from functools import lru_cache
from typing import Dict, List, Mapping, Optional, Tuple

import yaml
from markdown_it import MarkdownIt
from markdown_it.token import Token

from harness.domain.model import TextFile

PARSER = MarkdownIt("commonmark").enable("table")
FENCE = "---"


@dataclass(frozen=True)
class Block:
    """A list item or a top-level paragraph: its first line, and its first paragraph's text with wrapped lines joined."""

    line: int
    text: str


@dataclass(frozen=True)
class Section:
    """A level-two heading, the lines up to the next one, and the list items and top-level paragraphs in them."""

    name: str
    line: int
    lines: Tuple[str, ...]
    items: Tuple[Block, ...] = ()
    paragraphs: Tuple[Block, ...] = ()


@dataclass(frozen=True)
class Document:
    """A parsed file.

    frontmatter is None when the file has none, or it cannot be read, and problem then says why.
    body is every line after the frontmatter, which spans body_start lines.
    """

    file: TextFile
    frontmatter: Optional[Mapping[str, object]]
    problem: str
    body_start: int
    body: Tuple[str, ...]
    sections: Tuple[Section, ...]
    items: Tuple[Block, ...]
    tables: Tuple[int, ...]
    has_ordered_list: bool

    @property
    def section_names(self) -> Tuple[str, ...]:
        return tuple(section.name for section in self.sections)

    def section(self, name: str) -> Section:
        return next(section for section in self.sections if section.name == name)

    @property
    def fields(self) -> Mapping[str, object]:
        return self.frontmatter or {}


@lru_cache(maxsize=None)
def parse(file: TextFile) -> Document:
    frontmatter, problem, body_start = _frontmatter(file.lines)
    body = file.lines[body_start:]
    tokens = PARSER.parse("\n".join(body) + "\n")

    def line(token: Token) -> int:
        return body_start + (token.map[0] if token.map else 0) + 1

    items = tuple(Block(line(token), _first_text(tokens, index))
                  for index, token in enumerate(tokens) if token.type == "list_item_open")
    paragraphs = tuple(Block(line(token), _first_text(tokens, index))
                       for index, token in enumerate(tokens) if token.type == "paragraph_open" and token.level == 0)
    headings = [(line(token), _first_text(tokens, index)) for index, token in enumerate(tokens)
                if token.type == "heading_open" and token.markup == "##" and token.level == 0]
    ends = [heading_line for heading_line, _ in headings[1:]] + [body_start + len(body) + 1]
    sections = tuple(
        Section(name, start, file.lines[start:end - 1],
                tuple(block for block in items if start < block.line < end),
                tuple(block for block in paragraphs if start < block.line < end))
        for (start, name), end in zip(headings, ends))
    return Document(
        file=file,
        frontmatter=frontmatter,
        problem=problem,
        body_start=body_start,
        body=body,
        sections=sections,
        items=items,
        tables=tuple(line(token) for token in tokens if token.type == "table_open"),
        has_ordered_list=any(token.type == "ordered_list_open" for token in tokens),
    )


def _frontmatter(lines: Tuple[str, ...]) -> Tuple[Optional[Mapping[str, object]], str, int]:
    """The frontmatter's fields, why they cannot be read, and how many lines they span with their fences."""
    if not lines or lines[0] != FENCE:
        return None, "missing frontmatter", 0
    if FENCE not in lines[1:]:
        return None, "frontmatter is not closed", 0
    end = lines.index(FENCE, 1)
    try:
        fields = yaml.safe_load("\n".join(lines[1:end]))
    except yaml.YAMLError as failure:
        return None, f"frontmatter is not valid YAML: {_first_line(failure)}", end + 1
    if not isinstance(fields, dict):
        return None, "frontmatter must be a mapping of fields", end + 1
    named: Dict[str, object] = {str(name): value for name, value in fields.items()}
    return named, "", end + 1


def _first_text(tokens: List[Token], start: int) -> str:
    """The text of the first inline token after start, before the block that start opens is closed."""
    closing = tokens[start].type.replace("_open", "_close")
    depth = 0
    for token in tokens[start + 1:]:
        if token.type == tokens[start].type:
            depth += 1
        elif token.type == closing:
            if depth == 0:
                return ""
            depth -= 1
        elif token.type == "inline":
            return " ".join(part.strip() for part in token.content.split("\n"))
    return ""


def _first_line(failure: yaml.YAMLError) -> str:
    return str(failure).strip().split("\n", 1)[0]
