"""Test fixture management through the public command-line interface."""

import json
import subprocess
import sys
from pathlib import Path

import pytest
from click.testing import CliRunner, Result

from scripts import fixtures

BASELINE = "2027-01-01T10:30:00Z"
USAGE_ERROR = 2
EVENT = {
    "event_id": "event-original",
    "event_type": "completion",
    "event_pressure": "resolved",
    "name": "Reset kitchen",
    "household_id": "household-a",
    "space_id": "space-a",
    "subject_id": "activity-a",
    "created": BASELINE,
    "created_by": "member-current",
    "member_id": "member-current",
}


def write_records(collection: str, records: list[fixtures.Record]) -> None:
    """Write a controlled literal fixture list for a test."""
    spec = fixtures.COLLECTIONS[collection]
    rows = "".join(f"    {row!r},\n" for row in records)
    spec.path.write_text(
        f"{spec.variable} = [\n    # Existing fixture comment\n{rows}]\n",
        encoding="utf-8",
    )


@pytest.fixture
def fixture_data(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> fixtures.Dataset:
    """Use a minimal, independent dataset with two households."""
    monkeypatch.setattr(fixtures, "DATA", tmp_path)
    (tmp_path / "__init__.py").write_text(
        f"DATE_BASE_LINE = {BASELINE!r}\n", encoding="utf-8"
    )
    data = {
        "households": [
            {"household_id": "household-a", "name": "House A"},
            {"household_id": "household-b", "name": "House B"},
        ],
        "members": [
            {"member_id": "member-current", "name": "Current"},
            {"member_id": "member-former", "name": "Former"},
            {"member_id": "member-other", "name": "Other"},
        ],
        "memberships": [
            {
                "membership_id": f"membership-{member}-{event}",
                "household_id": household,
                "member_id": f"member-{member}",
                "membership_event": f"membership.{event}",
                "event_date": date,
            }
            for member, household, event, date in [
                ("current", "household-a", "joined", "2020-01-01T00:00:00Z"),
                ("former", "household-a", "joined", "2020-01-01T00:00:00Z"),
                ("former", "household-a", "left", "2025-01-01T00:00:00Z"),
                ("other", "household-b", "joined", "2020-01-01T00:00:00Z"),
            ]
        ],
        "spaces": [
            {
                "space_id": f"space-{key}",
                "household_id": f"household-{key}",
                "display_name": f"Kitchen {key.upper()}",
            }
            for key in ["a", "b"]
        ],
        "activities": [
            {
                "activity_id": f"activity-{key}",
                "household_id": f"household-{key}",
                "name": "Reset kitchen",
                "space_ids": [f"space-{key}"],
            }
            for key in ["a", "b"]
        ],
        "calendar": [
            {
                "calendar_id": f"calendar-{key}",
                "household_id": f"household-{key}",
                "name": "Visitors",
                "event_date": "2027-01-02",
                "duration": "PT2H",
                "created": BASELINE,
            }
            for key in ["a", "b"]
        ],
        "events": [EVENT.copy()],
    }
    for collection, records in data.items():
        write_records(collection, records)
    return data


@pytest.fixture
def runner(fixture_data: fixtures.Dataset) -> CliRunner:
    """Run commands with isolated fixture files."""
    return CliRunner()


def snapshot() -> dict[str, bytes]:
    """Capture fixture files for no-write and preservation assertions."""
    return {path.name: path.read_bytes() for path in fixtures.DATA.glob("*.py")}


def add(
    runner: CliRunner,
    collection: str,
    payload: object,
    *options: str,
    confirmation: str = "",
) -> Result:
    """Submit JSON through the real Click input option."""
    if confirmation:
        path = fixtures.DATA / "incoming.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        return runner.invoke(
            fixtures.cli,
            ["add", collection, "--input", str(path), *options],
            input=confirmation,
        )
    return runner.invoke(
        fixtures.cli,
        ["add", collection, "--input", "-", *options],
        input=json.dumps(payload),
    )


def test_committed_fixtures_validate(pytestconfig: pytest.Config) -> None:
    """Validate the whole checked-in fixture set via the script entry point."""
    result = subprocess.run(  # noqa: S603
        [sys.executable, "scripts/fixtures.py", "validate"],
        cwd=pytestconfig.rootpath,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "0 records/files with issues" in result.stdout


def test_validate_all(
    runner: CliRunner, fixture_data: fixtures.Dataset
) -> None:
    """Report counts for every collection, without rewriting files."""
    before = snapshot()
    result = runner.invoke(fixtures.cli, ["validate"])
    assert result.exit_code == 0, result.output
    for name, records in fixture_data.items():
        assert f"{name}: {len(records)}/{len(records)} valid" in result.output
    assert snapshot() == before


def test_validate_reports_multiple_errors(runner: CliRunner) -> None:
    """Report bad fields and references together and preserve input."""
    write_records(
        "spaces",
        [
            {"space_id": "space-bad", "household_id": "household-missing"},
            {
                "space_id": "space-extra",
                "household_id": "household-a",
                "display_name": "Hall",
                "extra": True,
            },
        ],
    )
    before = snapshot()
    result = runner.invoke(fixtures.cli, ["validate", "spaces"])
    assert result.exit_code == 1
    assert "display_name" in result.output
    assert "unknown households reference" in result.output
    assert "extra" in result.output
    assert "spaces: 0/2 valid" in result.output
    assert snapshot() == before


@pytest.mark.parametrize("command", ["validate", "add"])
@pytest.mark.parametrize(
    ("member", "expected_error"),
    [
        ("member-current", None),
        ("member-former", None),
        (None, None),
        ("member-other", "has no membership in household"),
        ("member-unknown", "unknown members reference"),
    ],
)
def test_event_membership_reference(
    runner: CliRunner,
    command: str,
    member: str | None,
    expected_error: str | None,
) -> None:
    """Recognise historical membership and reject unrelated members."""
    event = EVENT | {"event_id": "event-new", "member_id": member}
    if command == "validate":
        write_records("events", [event])
    before = snapshot()
    if command == "validate":
        result = runner.invoke(fixtures.cli, ["validate", "events"])
    else:
        result = add(runner, "events", event, "--yes")
    if expected_error is None:
        assert result.exit_code == 0, result.output
        if command == "add":
            assert (
                fixtures.read_list(fixtures.COLLECTIONS["events"])[2][-1]
                == event
            )
        else:
            assert snapshot() == before
    else:
        assert result.exit_code == 1, result.output
        assert expected_error in result.output
        assert snapshot() == before


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"space_id": "space-b"}, "belongs to another household"),
        ({"subject_id": "activity-b"}, "belongs to another household"),
        ({"subject_id": "calendar-b"}, "belongs to another household"),
        ({"subject_id": "missing"}, "missing or ambiguous reference"),
        ({"linked_event_id": "missing"}, "unknown events reference"),
        ({"created": None}, "created:"),
    ],
)
def test_event_invalid_reference_or_value(
    runner: CliRunner, changes: fixtures.Record, message: str
) -> None:
    """Reject invalid event references and report diagnostics."""
    event = EVENT | {"event_id": "event-new"} | changes
    before = snapshot()
    result = add(runner, "events", event, "--yes")
    assert result.exit_code == 1, result.output
    assert message in result.output
    assert snapshot() == before


def test_validate_duplicate_ids(runner: CliRunner) -> None:
    """Detect document identifier collisions across collections."""
    write_records(
        "spaces",
        [
            {
                "space_id": "household-a",
                "household_id": "household-a",
                "display_name": "Kitchen",
            }
        ],
    )
    result = runner.invoke(fixtures.cli, ["validate", "spaces"])
    assert result.exit_code == 1
    assert "duplicate document identifier" in result.output


def test_validate_missing_created(runner: CliRunner) -> None:
    """Existing records must explicitly record creation time."""
    event = EVENT.copy()
    event.pop("created")
    write_records("events", [event])
    before = snapshot()
    result = runner.invoke(fixtures.cli, ["validate", "events"])
    assert result.exit_code == 1
    assert "specify an explicit timestamp" in result.output
    assert snapshot() == before


def test_validate_diagnoses_add_normalises(runner: CliRunner) -> None:
    """Alert on raw empty references but normalise them on addition."""
    event = EVENT | {"event_id": "event-new", "space_id": ""}
    write_records("events", [event])
    before = snapshot()
    result = runner.invoke(fixtures.cli, ["validate", "events"])
    assert result.exit_code == 1
    assert "unknown spaces reference" in result.output
    assert snapshot() == before

    write_records("events", [EVENT])
    result = add(runner, "events", event, "--yes")
    assert result.exit_code == 0, result.output
    _, _, records = fixtures.read_list(fixtures.COLLECTIONS["events"])
    assert records[-1]["space_id"] is None


def test_validate_does_not_execute_fixture(runner: CliRunner) -> None:
    """Reject nonliteral lists without executing arbitrary Python."""
    path = fixtures.COLLECTIONS["spaces"].path
    path.write_text(
        'raise RuntimeError("must not execute")\nSPACES = make_spaces()\n',
        encoding="utf-8",
    )
    before = snapshot()
    result = runner.invoke(fixtures.cli, ["validate", "spaces"])
    assert result.exit_code == 1
    assert "Expected one literal SPACES list" in result.output
    assert snapshot() == before


def test_list_filters_household(runner: CliRunner) -> None:
    """List only matching IDs and their human-readable labels."""
    result = runner.invoke(
        fixtures.cli, ["list", "spaces", "--household", "household-a"]
    )
    assert result.exit_code == 0
    assert result.output.splitlines() == ["space-a  Kitchen A"]


def test_list_membership_labels(runner: CliRunner) -> None:
    """Include member and lifecycle event in a membership listing."""
    result = runner.invoke(
        fixtures.cli, ["list", "memberships", "--household", "household-a"]
    )
    assert result.exit_code == 0
    assert "member-former | membership.left" in result.output
    assert "member-other" not in result.output


def test_list_rejects_unscoped_household_filter(runner: CliRunner) -> None:
    """Reject a household filter on a globally scoped collection."""
    result = runner.invoke(
        fixtures.cli, ["list", "members", "--household", "household-a"]
    )
    assert result.exit_code == 1
    assert "not household-scoped" in result.output


@pytest.mark.parametrize("collection", list(fixtures.COLLECTIONS))
def test_schema(runner: CliRunner, collection: str) -> None:
    """Expose the model's schema as machine-readable JSON."""
    result = runner.invoke(fixtures.cli, ["schema", collection])
    assert result.exit_code == 0
    assert json.loads(result.output) == (
        fixtures.COLLECTIONS[collection].model.model_json_schema()
    )


@pytest.mark.parametrize("command", ["validate", "list", "schema", "add"])
def test_unknown_collection(runner: CliRunner, command: str) -> None:
    """Reject misspelt collection names at the CLI boundary."""
    result = runner.invoke(fixtures.cli, [command, "unknown"])
    assert result.exit_code == USAGE_ERROR
    assert "Invalid value" in result.output


@pytest.mark.parametrize(
    ("options", "confirmation"),
    [(["--dry-run"], ""), ([], "n\n")],
)
def test_add_without_writing(
    runner: CliRunner, options: list[str], confirmation: str
) -> None:
    """Dry runs and declined prompts leave every fixture unchanged."""
    before = snapshot()
    result = add(
        runner,
        "members",
        {"name": "New"},
        *options,
        confirmation=confirmation,
    )
    assert result.exit_code == 0, result.output
    assert "New" in result.output
    assert snapshot() == before


def test_add_generates_id_and_preserves_contents(runner: CliRunner) -> None:
    """Generate an ID and append a confirmed record without rewriting others."""
    path = fixtures.COLLECTIONS["members"].path
    before = snapshot()
    existing = fixtures.read_list(fixtures.COLLECTIONS["members"])[2]
    result = add(runner, "members", {"name": "  New  "}, confirmation="y\n")
    assert result.exit_code == 0, result.output
    records = fixtures.read_list(fixtures.COLLECTIONS["members"])[2]
    assert records[:-1] == existing
    assert records[-1]["name"] == "New"
    assert records[-1]["member_id"].startswith("member-")
    assert path.read_bytes().startswith(before[path.name].rsplit(b"]", 1)[0])
    assert {
        name: content
        for name, content in snapshot().items()
        if name != path.name
    } == {
        name: content for name, content in before.items() if name != path.name
    }


def test_add_batch_links_and_baseline(runner: CliRunner) -> None:
    """Validate a batch together, including references to incoming records."""
    first = EVENT | {"event_id": "event-first"}
    first.pop("created")
    second = first | {
        "event_id": "event-second",
        "linked_event_id": "event-first",
    }
    result = add(runner, "events", [first, second], "--yes")
    assert result.exit_code == 0, result.output
    records = fixtures.read_list(fixtures.COLLECTIONS["events"])[2]
    assert [row["event_id"] for row in records] == [
        "event-original",
        "event-first",
        "event-second",
    ]
    assert all(row["created"] == BASELINE for row in records)
    assert records[-1]["linked_event_id"] == "event-first"


@pytest.mark.parametrize(
    "payload",
    [
        [],
        "not an object",
        [
            {"name": "Valid"},
            {"member_id": "member-current", "name": "Duplicate"},
        ],
        [{"name": "Valid"}, {"name": ""}],
    ],
)
def test_add_invalid_batch_is_atomic(
    runner: CliRunner, payload: object
) -> None:
    """Never append a partial batch or overwrite duplicate records."""
    before = snapshot()
    result = add(runner, "members", payload, "--yes")
    assert result.exit_code == 1
    assert snapshot() == before


def test_add_invalid_json(runner: CliRunner) -> None:
    """Report invalid JSON rather than touching files."""
    before = snapshot()
    result = runner.invoke(
        fixtures.cli,
        ["add", "members", "--input", "-", "--yes"],
        input="{broken",
    )
    assert result.exit_code == 1
    assert "Unable to read input" in result.output
    assert snapshot() == before


def test_add_refuses_unsafe_append(runner: CliRunner) -> None:
    """Preserve a source file when append verification fails."""
    path = fixtures.COLLECTIONS["members"].path
    path.write_text(
        "MEMBERS = [\n"
        '    {"member_id": "member-existing", "name": "Existing"}\n'
        "]\n",
        encoding="utf-8",
    )
    before = snapshot()
    result = add(runner, "members", {"name": "New"}, "--yes")
    assert result.exit_code == 1
    assert "Unable to append" in result.output
    assert snapshot() == before


def test_add_cannot_inspect_broken_collection(runner: CliRunner) -> None:
    """Do not append if another required collection cannot be inspected."""
    fixtures.COLLECTIONS["spaces"].path.write_text(
        "SPACES = [", encoding="utf-8"
    )
    before = snapshot()
    result = add(runner, "members", {"name": "New"}, "--yes")
    assert result.exit_code == 1
    assert "Cannot inspect spaces" in result.output
    assert snapshot() == before


@pytest.mark.parametrize("collection", list(fixtures.COLLECTIONS))
def test_add_each_collection(
    runner: CliRunner, fixture_data: fixtures.Dataset, collection: str
) -> None:
    """Append to every supported collection using a generated identifier."""
    spec = fixtures.COLLECTIONS[collection]
    row = fixture_data[collection][0].copy()
    row.pop(spec.id_field)
    row.pop("created", None)
    result = add(runner, collection, row, "--yes")
    assert result.exit_code == 0, result.output
    records = fixtures.read_list(spec)[2]
    assert records[:-1] == fixture_data[collection]
    assert records[-1][spec.id_field].startswith(f"{spec.namespace}-")
    assert records[-1][spec.id_field] not in {
        record[spec.id_field] for record in records[:-1]
    }
    if collection in {"calendar", "events"}:
        assert records[-1]["created"] == BASELINE


def test_add_editor_template(
    runner: CliRunner, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Supply the editor with a domain-derived JSON template."""
    before = snapshot()

    def edit(content: str, *, extension: str) -> str:
        assert extension == ".json"
        draft = json.loads(content)
        assert draft["event_id"].startswith("event-")
        assert draft["created"] == BASELINE
        assert draft["name"] is None
        return json.dumps(
            EVENT | {"event_id": draft["event_id"], "created": draft["created"]}
        )

    monkeypatch.setattr(fixtures.click, "edit", edit)
    result = runner.invoke(fixtures.cli, ["add", "events", "--dry-run"])
    assert result.exit_code == 0, result.output
    assert "Validated; no changes written." in result.output
    assert snapshot() == before


def test_add_editor_cancel(
    runner: CliRunner, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A closed editor without changes exits without writing."""
    before = snapshot()
    monkeypatch.setattr(fixtures.click, "edit", lambda *args, **kwargs: None)
    result = runner.invoke(fixtures.cli, ["add", "events"])
    assert result.exit_code == 0
    assert "No changes." in result.output
    assert snapshot() == before


def test_add_creates_missing_event_file(runner: CliRunner) -> None:
    """Create an event fixture module if it has not yet been created."""
    spec = fixtures.COLLECTIONS["events"]
    spec.path.unlink()
    result = add(runner, "events", EVENT, "--yes")
    assert result.exit_code == 0, result.output
    assert fixtures.read_list(spec)[2] == [EVENT]
