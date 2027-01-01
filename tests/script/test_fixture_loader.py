"""Test static household definitions and fixture hydration."""

import ast
from copy import deepcopy
from datetime import datetime, timedelta
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

import pytest
from pydantic import ValidationError

from alder.domain.activity import Activity
from alder.domain.calendar import CalendarEntry
from local_data import DATE_BASE_LINE, HOUSEHOLDS, UNASSIGNED_MEMBERS
from scripts.fixture_loader import Record, fixture_id, load_fixtures

DEFINITIONS: tuple[Record, ...] = HOUSEHOLDS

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


def test_evaluation_baseline() -> None:
    """R-BICEP: Right."""
    baseline = datetime.fromisoformat(DATE_BASE_LINE)
    assert baseline.utcoffset() == timedelta(0)


@pytest.mark.parametrize("definition", HOUSEHOLDS, ids=lambda row: row["key"])
def test_household_definition(definition: Record) -> None:
    """R-BICEP: Cross-check."""
    fixtures = load_fixtures()
    household_id = fixture_id("household", definition["key"])
    household = next(
        h for h in fixtures.households if h.household_id == household_id
    )
    assert household.name == definition["name"]
    assert household.timezone == definition["timezone"]

    members = {member.member_id for member in fixtures.members}
    for row in definition.get("members", []):
        assert fixture_id("member", row["key"]) in members

    for collection in (
        "memberships",
        "spaces",
        "activities",
        "calendar_entries",
        "events",
    ):
        records = [
            model
            for model in getattr(fixtures, collection)
            if model.household_id == household_id
        ]
        assert len(records) == len(definition.get(collection, []))

    space_ids = {
        space.space_id
        for space in fixtures.spaces
        if space.household_id == household_id
    }
    member_ids = {
        membership.member_id
        for membership in fixtures.memberships
        if membership.household_id == household_id
    }
    activity_ids = {
        activity.activity_id
        for activity in fixtures.activities
        if activity.household_id == household_id
    }
    calendar_ids = {
        entry.calendar_id
        for entry in fixtures.calendar_entries
        if entry.household_id == household_id
    }
    events = [
        event for event in fixtures.events if event.household_id == household_id
    ]
    event_ids = {event.event_id for event in events}
    assert member_ids <= members

    space_linked: list[Activity | CalendarEntry] = [
        *fixtures.activities,
        *fixtures.calendar_entries,
    ]
    for model in space_linked:
        if model.household_id == household_id:
            assert set(model.space_ids) <= space_ids
    for record, event in zip(definition.get("events", []), events, strict=True):
        assert event.space_id is None or event.space_id in space_ids
        assert event.subject_id is None or event.subject_id in (
            activity_ids | calendar_ids
        )
        assert (
            event.linked_event_id is None or event.linked_event_id in event_ids
        )
        assert event.member_id is None or event.member_id in member_ids
        if record["created_by"].startswith("member:"):
            assert event.created_by in members
        else:
            assert event.created_by == record["created_by"]
        if record.get("occurrence"):
            assert event.occurrence_id == fixture_id(
                "occurrence", record["occurrence"], definition["key"]
            )
        else:
            assert event.occurrence_id is None

    selections = [
        s for s in fixtures.home_selections if s.household_id == household_id
    ]
    assert len(selections) == int(definition.get("home_selection") is not None)
    for selection in selections:
        assert set(selection.activity_ids) <= activity_ids


def test_unassigned_members() -> None:
    """R-BICEP: Boundary."""
    fixtures = load_fixtures((), UNASSIGNED_MEMBERS)
    assert [member.name for member in fixtures.members] == [
        row["name"] for row in UNASSIGNED_MEMBERS
    ]
    assert fixtures.households == []
    assert fixtures.memberships == []


def test_minimal_household() -> None:
    """R-BICEP: Boundary."""
    fixtures = load_fixtures(({"key": "home", "name": "Home"},), [])
    assert len(fixtures.documents()) == 1
    assert not fixtures.home_selections


def test_fixture_ids_are_stable() -> None:
    """R-BICEP: Cross-check."""
    original = load_fixtures()
    definitions = deepcopy(DEFINITIONS)
    for definition in definitions:
        for collection in (
            "spaces",
            "events",
            "activities",
            "memberships",
            "calendar_entries",
            "members",
        ):
            definition[collection].reverse()
    reordered = load_fixtures(tuple(reversed(definitions)))
    assert {
        document.document_id: document.data for document in original.documents()
    } == {
        document.document_id: document.data
        for document in reordered.documents()
    }

    assert {item.membership_id: item for item in original.memberships} == {
        item.membership_id: item for item in reordered.memberships
    }
    assert {item.calendar_id: item for item in original.calendar_entries} == {
        item.calendar_id: item for item in reordered.calendar_entries
    }


@pytest.mark.parametrize(
    ("namespace", "key", "household"),
    [
        ("member", "test-person", ""),
        ("calendar", "visit", "test-home"),
        ("membership", "joined", "test-home"),
        ("occurrence", "clean", "test-home"),
    ],
)
def test_fixture_uuid_seed_unchanged(
    namespace: str, key: str, household: str
) -> None:
    """R-BICEP: Cross-check."""
    expected = uuid5(
        NAMESPACE_URL, f"alder/fixtures/{namespace}/{household}/{key}"
    )
    assert fixture_id(namespace, key, household) == f"{namespace}-{expected}"


def test_fixture_loads_are_isolated() -> None:
    """R-BICEP: Right."""
    original = deepcopy(DEFINITIONS)
    first = load_fixtures()
    second = load_fixtures()
    first.activities[0].space_ids.clear()
    first.households[0].name = "Changed"
    assert second.activities[0].space_ids
    assert second.households[0].name == original[0]["name"]
    assert original == HOUSEHOLDS


@pytest.mark.parametrize("key", ["", "with spaces", "bad/key", "UPPER"])
def test_invalid_fixture_key(key: str) -> None:
    """R-BICEP: Error."""
    with pytest.raises(ValueError, match="Invalid fixture key"):
        load_fixtures(({"key": key, "name": "Home"},), [])


def test_missing_fixture_key() -> None:
    """R-BICEP: Error."""
    with pytest.raises(ValidationError, match="key"):
        load_fixtures(({"name": "Home"},), [])


def test_household_scoped_keys() -> None:
    """R-BICEP: Boundary."""
    first = {
        "key": "first",
        "name": "First",
        "spaces": [{"key": "kitchen", "display_name": "Kitchen"}],
    }
    second = deepcopy(first)
    second.update(key="second", name="Second")
    fixtures = load_fixtures((first, second), [])
    assert fixtures.spaces[0].space_id != fixtures.spaces[1].space_id


def test_cross_household_reference_rejected() -> None:
    """R-BICEP: Error."""
    first = {
        "key": "first",
        "name": "First",
        "spaces": [{"key": "kitchen", "display_name": "Kitchen"}],
    }
    second = {
        "key": "second",
        "name": "Second",
        "activities": [
            {
                "key": "reset",
                "name": "Reset kitchen",
                "spaces": ["kitchen"],
            }
        ],
    }
    with pytest.raises(ValueError, match="Unknown space"):
        load_fixtures((first, second), [])


def test_shared_household_member() -> None:
    """R-BICEP: Right."""
    first = {
        "key": "first",
        "name": "First",
        "members": [{"key": "person", "name": "Person"}],
        "memberships": [
            {
                "key": "join",
                "member": "person",
                "membership_event": "membership.joined",
                "event_date": DATE_BASE_LINE,
            }
        ],
    }
    second = deepcopy(first)
    second.update(key="second", name="Second", members=[])
    fixtures = load_fixtures((first, second), [])
    assert len(fixtures.members) == 1
    for membership in fixtures.memberships:
        assert membership.member_id == fixtures.members[0].member_id
    assert (
        fixtures.memberships[0].household_id
        != fixtures.memberships[1].household_id
    )


def test_missing_space_key() -> None:
    """R-BICEP: Error."""
    definition = {
        "key": "home",
        "name": "Home",
        "spaces": [{"display_name": "Kitchen"}],
    }
    with pytest.raises(ValueError, match="Invalid space key"):
        load_fixtures((definition,), [])


def test_duplicate_household_key() -> None:
    """R-BICEP: Error."""
    definition = {"key": "home", "name": "Home"}
    with pytest.raises(ValueError, match="Duplicate household key"):
        load_fixtures((definition, definition), [])


@pytest.mark.parametrize(
    "collection",
    [
        "members",
        "memberships",
        "spaces",
        "activities",
        "calendar_entries",
        "events",
    ],
)
def test_duplicate_fixture_key(collection: str) -> None:
    """R-BICEP: Error."""
    definition = deepcopy(DEFINITIONS[0])
    definition[collection].append(definition[collection][0])
    with pytest.raises(ValueError, match="Duplicate .* key"):
        load_fixtures((definition,), [])


@pytest.mark.parametrize(
    ("collection", "field", "value", "message"),
    [
        ("activities", "spaces", ["other-kitchen"], "Unknown space"),
        ("calendar_entries", "spaces", ["other-kitchen"], "Unknown space"),
        ("memberships", "member", "missing", "Unknown member"),
        ("events", "space", "other-kitchen", "Unknown space"),
        ("events", "subject", "activity:unknown", "Unknown subject"),
        ("events", "subject", "calendar:unknown", "Unknown subject"),
        ("events", "linked_event", "missing", "Unknown linked_event"),
        ("events", "member", "missing", "Unknown member"),
        ("events", "created_by", "member:missing", "Unknown member"),
    ],
)
def test_invalid_reference(
    collection: str, field: str, value: object, message: str
) -> None:
    """R-BICEP: Error."""
    definition = deepcopy(DEFINITIONS[0])
    definition[collection][0][field] = value
    with pytest.raises(ValueError, match=message):
        load_fixtures((definition,), [])


def test_event_member_requires_membership() -> None:
    """R-BICEP: Error."""
    definition = deepcopy(DEFINITIONS[0])
    definition["events"][0]["member"] = UNASSIGNED_MEMBERS[0]["key"]
    with pytest.raises(ValueError, match="Unknown member"):
        load_fixtures((definition,), UNASSIGNED_MEMBERS)


@pytest.mark.parametrize("collection", ["events", "calendar_entries"])
def test_recorded_timestamp_required(collection: str) -> None:
    """R-BICEP: Error."""
    definition = deepcopy(DEFINITIONS[0])
    definition[collection][0].pop("created")
    with pytest.raises(ValueError, match="creation timestamp"):
        load_fixtures((definition,), [])


def test_invalid_domain_field() -> None:
    """R-BICEP: Error."""
    definition = deepcopy(DEFINITIONS[0])
    definition["activities"][0]["effort"] = "impossible"
    with pytest.raises(ValidationError, match="effort"):
        load_fixtures((definition,), [])


def test_explicit_id_rejected() -> None:
    """R-BICEP: Error."""
    definition = deepcopy(DEFINITIONS[0])
    definition["spaces"][0]["space_id"] = "space-explicit"
    with pytest.raises(ValueError, match="explicit IDs"):
        load_fixtures((definition,), [])


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("activities", ["missing"], "Unknown activity"),
        ("context", [{"reference": "calendar:missing"}], "Unknown context"),
        ("household_id", "household-1", "explicit IDs"),
    ],
)
def test_invalid_home_reference(
    field: str, value: object, message: str
) -> None:
    """R-BICEP: Error."""
    definition = deepcopy(DEFINITIONS[0])
    definition["home_selection"][field] = value
    with pytest.raises(ValueError, match=message):
        load_fixtures((definition,), [])


def test_invalid_home_selection() -> None:
    """R-BICEP: Error."""
    definition = deepcopy(DEFINITIONS[0])
    definition["home_selection"]["message"] = {"heading": "Welcome"}
    with pytest.raises(ValidationError, match="body"):
        load_fixtures((definition,), [])
