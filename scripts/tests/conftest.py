"""Fixtures shared by every test module."""

from pathlib import Path

import pytest

from harness.entities.model import RepositorySnapshot
from tests.samples import valid_snapshot


@pytest.fixture
def snapshot() -> RepositorySnapshot:
    return valid_snapshot()


@pytest.fixture
def base(tmp_path: Path) -> Path:
    """A temporary folder, resolved, so paths compare equal to the ones the code resolves."""
    return tmp_path.resolve()
