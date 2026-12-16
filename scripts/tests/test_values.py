"""The base every model shares: strict, closed and frozen, and replace() validates like a new value."""

import pytest
from pydantic import ValidationError

from harness.entities.files import TextFile
from harness.entities.model import ChangeSet


def test_a_value_of_the_wrong_type_is_refused_not_converted():
    with pytest.raises(ValidationError):
        TextFile(path="README.md", text=1)  # ty: ignore[invalid-argument-type]
    with pytest.raises(ValidationError):
        ChangeSet(base="main", changed_files=["README.md"])  # ty: ignore[invalid-argument-type]


def test_a_misspelt_field_is_refused():
    with pytest.raises(ValidationError):
        TextFile(path="README.md", txt="")  # ty: ignore[missing-argument, unknown-argument]


def test_a_value_cannot_change():
    file = TextFile(path="README.md", text="")
    with pytest.raises(ValidationError):
        file.path = "CLAUDE.md"  # ty: ignore[invalid-assignment]


def test_replace_validates_the_changed_fields():
    file = TextFile(path="README.md", text="")
    assert file.replace(text="new") == TextFile(path="README.md", text="new")
    with pytest.raises(ValidationError):
        file.replace(text=1)
    with pytest.raises(ValidationError):
        file.replace(txt="new")
