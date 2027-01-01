"""Test the static fixture boundary and development loader."""

import ast
from copy import deepcopy
from pathlib import Path

import pytest
from pydantic import ValidationError

from local_data.presentation import HOME_SELECTIONS
from scripts import fixture_loader

LOCAL_DATA = Path(__file__).resolve().parents[2] / "local_data"


@pytest.mark.parametrize(
    "path",
    sorted(
        path for path in LOCAL_DATA.glob("*.py") if path.name != "__init__.py"
    ),
    ids=lambda path: path.name,
)
def test_fixture_module_contains_literal_data(path: Path) -> None:
    """R-BICEP: Right."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    statements = tree.body[1:] if ast.get_docstring(tree) else tree.body
    assert statements
    for statement in statements:
        assert isinstance(statement, ast.Assign)
        ast.literal_eval(statement.value)


def test_fixture_exports_remain_static() -> None:
    """R-BICEP: Right."""
    path = LOCAL_DATA / "__init__.py"
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for statement in tree.body:
        assert isinstance(statement, (ast.Expr, ast.ImportFrom, ast.Assign))
        if isinstance(statement, ast.ImportFrom):
            assert statement.level == 1
    assert not any(isinstance(node, ast.Call) for node in ast.walk(tree))


def test_home_selection_loader_preserves_fixture_data() -> None:
    """R-BICEP: Right."""
    original = deepcopy(HOME_SELECTIONS)
    selections = fixture_loader.home_selections()
    assert len(selections) == len(original)
    assert original == HOME_SELECTIONS


@pytest.mark.parametrize(
    "record",
    [
        {},
        {"household_id": "household-1", "extra": "unexpected"},
        {"household_id": "household-1", "message": {"heading": "Welcome"}},
    ],
)
def test_invalid_home_selection_record(
    monkeypatch: pytest.MonkeyPatch, record: dict[str, object]
) -> None:
    """R-BICEP: Error."""
    monkeypatch.setattr(fixture_loader, "HOME_SELECTIONS", [record])
    with pytest.raises(ValidationError):
        fixture_loader.home_selections()


def test_event_loader_requires_recorded_timestamp(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """R-BICEP: Error."""
    monkeypatch.setattr(fixture_loader, "EVENTS", [{}])
    with pytest.raises(ValueError, match="creation timestamp"):
        fixture_loader.event_documents()
