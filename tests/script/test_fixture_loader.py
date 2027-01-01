"""Test static household definitions and fixture hydration."""

import ast
from pathlib import Path

import pytest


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
