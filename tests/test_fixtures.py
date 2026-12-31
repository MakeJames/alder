"""Test fixture event membership references."""

import importlib
import json
import shutil
from pathlib import Path
from types import ModuleType

import pytest
from click.testing import CliRunner


@pytest.fixture
def fixtures_module(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> ModuleType:
    """Use a temporary copy of the development fixtures."""
    root = Path(__file__).resolve().parents[1]
    monkeypatch.syspath_prepend(str(root))
    module = importlib.import_module("scripts.fixtures")
    data = tmp_path / "local_data"
    shutil.copytree(root / "local_data", data)
    monkeypatch.setattr(module, "DATA", data)
    return module


@pytest.mark.parametrize("command", ["validate", "add"])
@pytest.mark.parametrize(
    ("member", "expected_error"),
    [
        ("same", None),
        ("former", None),
        ("none", None),
        ("other", "has no membership in household"),
        ("unknown", "unknown members reference"),
    ],
)
def test_event_membership_reference(
    fixtures_module: ModuleType, command: str, member: str, expected_error: str
) -> None:
    """Both commands check household membership, including former members."""
    data, errors = fixtures_module.load()
    assert not errors
    event = data["events"][0].copy()
    if member == "former":
        membership = next(
            row
            for row in data["memberships"]
            if row["membership_event"] == "membership.left"
        )
        event["household_id"] = membership["household_id"]
        event["member_id"] = membership["member_id"]
        event.pop("space_id", None)
        event.pop("subject_id", None)
    elif member == "none":
        event.pop("member_id", None)
    elif member == "other":
        event["member_id"] = next(
            row["member_id"]
            for row in data["memberships"]
            if row["household_id"] != event["household_id"]
        )
    elif member == "unknown":
        event["member_id"] = "member-unknown"

    path = fixtures_module.COLLECTIONS["events"].path
    content = repr(event) + "," if command == "validate" else ""
    path.write_text(
        f"EVENTS = [\n{content}\n]\n",
        encoding="utf-8",
    )
    before = path.read_text(encoding="utf-8")
    runner = CliRunner()
    if command == "validate":
        result = runner.invoke(fixtures_module.cli, ["validate", "events"])
    else:
        result = runner.invoke(
            fixtures_module.cli,
            ["add", "events", "--input", "-", "--yes"],
            input=json.dumps(event),
        )

    if expected_error is None:
        assert result.exit_code == 0, result.output
    else:
        assert result.exit_code != 0
        assert expected_error in result.output
        assert path.read_text(encoding="utf-8") == before
