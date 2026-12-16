"""Files as the rules read them: their text, and the Markdown documents and output specs parsed from them.

The adapters do the parsing; the rules never parse anything themselves. Every line number is the
file's, counted from 1.
"""

from dataclasses import dataclass
from typing import Mapping, Optional, Tuple


@dataclass(frozen=True)
class TextFile:
    """A file's path, relative to the repository root, and its text."""

    path: str
    text: str

    @property
    def lines(self) -> Tuple[str, ...]:
        lines = self.text.split("\n")
        return tuple(lines[:-1] if lines and lines[-1] == "" else lines)

    @property
    def name(self) -> str:
        return self.path.rsplit("/", 1)[-1]


# Every file in a folder by name; None for a file that is not UTF-8 text.
FolderFiles = Mapping[str, Optional[TextFile]]


def text_files(files: FolderFiles) -> Tuple[TextFile, ...]:
    """The files that are text, in name order."""
    return tuple(file for _, file in sorted(files.items()) if file is not None)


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


@dataclass(frozen=True)
class Spec:
    """An output spec as read.

    value is the parsed JSON, or None when it is not valid JSON; json_problem then holds the line
    and the reason. schema_problem says why a JSON object is not a valid JSON Schema, or is empty.
    """

    value: object = None
    json_problem: Optional[Tuple[int, str]] = None
    schema_problem: str = ""
