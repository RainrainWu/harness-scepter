"""Parses Markdown into Documents: the frontmatter as YAML, the body as CommonMark with tables.

Headings, list items and tables inside code blocks are therefore never mistaken for structure.
"""

from collections.abc import Mapping

import yaml
from markdown_it import MarkdownIt
from markdown_it.token import Token

from harness.entities.files import Block, Document, Section, TextFile

PARSER = MarkdownIt("commonmark").enable("table")
FENCE = "---"


class MarkdownReader:
    """Implements DocumentReader with markdown-it-py and PyYAML."""

    def document(self, file: TextFile) -> Document:
        return parse(file)


def parse(file: TextFile) -> Document:
    frontmatter, problem, body_start = _frontmatter(file.lines)
    body = file.lines[body_start:]
    tokens = PARSER.parse("\n".join(body) + "\n")

    def line(token: Token) -> int:
        return body_start + (token.map[0] if token.map else 0) + 1

    items = tuple(
        Block(line=line(token), text=_first_text(tokens, index))
        for index, token in enumerate(tokens)
        if token.type == "list_item_open"
    )
    paragraphs = tuple(
        Block(line=line(token), text=_first_text(tokens, index))
        for index, token in enumerate(tokens)
        if token.type == "paragraph_open" and token.level == 0
    )
    headings = [
        (line(token), _first_text(tokens, index))
        for index, token in enumerate(tokens)
        if token.type == "heading_open" and token.markup == "##" and token.level == 0
    ]
    ends = [heading_line for heading_line, _ in headings[1:]] + [body_start + len(body) + 1]
    sections = tuple(
        Section(
            name=name,
            line=start,
            lines=file.lines[start : end - 1],
            items=tuple(block for block in items if start < block.line < end),
            paragraphs=tuple(block for block in paragraphs if start < block.line < end),
        )
        for (start, name), end in zip(headings, ends, strict=False)
    )
    return Document(
        file=file,
        frontmatter=frontmatter,
        problem=problem,
        body_start=body_start,
        body=body,
        sections=sections,
        items=items,
        tables=tuple(line(token) for token in tokens if token.type == "table_open"),
        ordered_lists=tuple(line(token) for token in tokens if token.type == "ordered_list_open"),
    )


def _frontmatter(lines: tuple[str, ...]) -> tuple[Mapping[str, object] | None, str, int]:
    """The frontmatter's fields, why they cannot be read, and how many lines they span with their fences."""
    if not lines or lines[0] != FENCE:
        return None, "missing frontmatter", 0
    if FENCE not in lines[1:]:
        return None, "frontmatter is not closed", 0
    end = lines.index(FENCE, 1)
    try:
        fields = yaml.safe_load("\n".join(lines[1:end]))
    except yaml.YAMLError as failure:
        return None, f"frontmatter is not valid YAML: {str(failure).strip().splitlines()[0]}", end + 1
    if not isinstance(fields, dict):
        return None, "frontmatter must be a mapping of fields", end + 1
    return fields, "", end + 1


def _first_text(tokens: list[Token], start: int) -> str:
    """The text of the block opened at start: a heading's or paragraph's, or a list item's own first paragraph.

    markdown-it puts that text in the token right after the opening one, or one further for a list item.
    """
    inline = next((token for token in tokens[start + 1 : start + 3] if token.type == "inline"), None)
    return " ".join(part.strip() for part in inline.content.split("\n")) if inline else ""
