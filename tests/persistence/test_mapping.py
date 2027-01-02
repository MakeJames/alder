"""Test the document representation of domain models."""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from alder.domain.activity import Activity, Effort, MaintenanceWindow
from alder.domain.calendar import CalendarEntry
from alder.domain.household import Household, Space
from alder.domain.membership import Member
from alder.persistence.document import Document, JsonValue
from alder.persistence.mapping import (
    ACTIVITY_MAPPER,
    CALENDAR_MAPPER,
    EVENT_MAPPER,
    HOUSEHOLD_MAPPER,
    MEMBER_MAPPER,
    SPACE_MAPPER,
    DocumentMappingError,
)
from tests.identifiers import sample_id
from tests.persistence.journal_contract import example_event


def test_household_round_trip() -> None:
    """R-BICEP: Inverse."""
    model = Household(
        household_id=sample_id("household-1"), name="Home", timezone="UTC"
    )
    document = HOUSEHOLD_MAPPER.to_document(model, revision="opaque")
    assert document == Document(
        sample_id("household-1"),
        {
            "type": "household",
            "schema_version": 1,
            "name": "Home",
            "timezone": "UTC",
        },
        "opaque",
    )
    assert HOUSEHOLD_MAPPER.from_document(document) == model


def test_member_round_trip() -> None:
    """R-BICEP: Inverse."""
    model = Member(
        member_id=sample_id("member-1"),
        name="Member",
        email="member@example.com",
    )
    document = MEMBER_MAPPER.to_document(model)
    assert document == Document(
        sample_id("member-1"),
        {
            "type": "member",
            "schema_version": 1,
            "name": "Member",
            "email": "member@example.com",
            "phone": None,
        },
    )
    assert MEMBER_MAPPER.from_document(document) == model


def test_space_round_trip() -> None:
    """R-BICEP: Inverse."""
    model = Space(
        space_id=sample_id("space-1"),
        household_id=sample_id("household-1"),
        display_name="Kitchen",
    )
    document = SPACE_MAPPER.to_document(model)
    assert document == Document(
        sample_id("space-1"),
        {
            "type": "space",
            "schema_version": 1,
            "household_id": sample_id("household-1"),
            "display_name": "Kitchen",
        },
    )
    assert SPACE_MAPPER.from_document(document) == model


def test_activity_round_trip() -> None:
    """R-BICEP: Inverse."""
    model = Activity(
        activity_id=sample_id("activity-1"),
        household_id=sample_id("household-1"),
        name="Reset kitchen",
        description="Clean surfaces.",
        guidance="Wipe the worktop.",
        space_ids=[sample_id("space-1")],
        window=MaintenanceWindow(
            preferred=timedelta(days=3), outer=timedelta(days=7)
        ),
        duration=timedelta(minutes=25),
        effort=Effort.HIGH,
    )
    document = ACTIVITY_MAPPER.to_document(model)
    assert document == Document(
        sample_id("activity-1"),
        {
            "type": "activity",
            "schema_version": 1,
            "household_id": sample_id("household-1"),
            "name": "Reset kitchen",
            "description": "Clean surfaces.",
            "guidance": "Wipe the worktop.",
            "space_ids": [sample_id("space-1")],
            "window": {"preferred": "P3D", "outer": "P7D"},
            "duration": "PT25M",
            "effort": "high",
        },
    )
    assert ACTIVITY_MAPPER.from_document(document) == model


def test_wrong_namespace() -> None:
    """R-BICEP: Error."""
    with pytest.raises(DocumentMappingError, match="expected an identifier"):
        HOUSEHOLD_MAPPER.to_document(
            Household(
                household_id=sample_id("household-1"), name="Home"
            ).model_copy(update={"household_id": sample_id("space-1")})
        )


def test_empty_namespace_value() -> None:
    """R-BICEP: Boundary."""
    with pytest.raises(DocumentMappingError, match="expected an identifier"):
        HOUSEHOLD_MAPPER.from_document(
            Document("household-", {"type": "household", "schema_version": 1})
        )


def test_wrong_document_type() -> None:
    """R-BICEP: Error."""
    doc = Document(
        sample_id("household-1"),
        {"type": "member", "schema_version": 1, "name": "Home"},
    )
    with pytest.raises(DocumentMappingError, match="expected type") as error:
        HOUSEHOLD_MAPPER.from_document(doc)
    assert error.value.document_id == doc.document_id


def test_missing_document_type() -> None:
    """R-BICEP: Error."""
    doc = Document(
        sample_id("household-1"), {"schema_version": 1, "name": "Home"}
    )
    with pytest.raises(DocumentMappingError, match="expected type"):
        HOUSEHOLD_MAPPER.from_document(doc)


@pytest.mark.parametrize("version", [None, True, 1.0, "1", 0, 2])
def test_unsupported_schema_version(version: JsonValue) -> None:
    """R-BICEP: Boundary."""
    doc = Document(
        sample_id("household-1"),
        {"type": "household", "schema_version": version, "name": "Home"},
    )
    with pytest.raises(
        DocumentMappingError, match="unsupported schema version"
    ):
        HOUSEHOLD_MAPPER.from_document(doc)


def test_missing_schema_version() -> None:
    """R-BICEP: Error."""
    doc = Document(
        sample_id("household-1"), {"type": "household", "name": "Home"}
    )
    with pytest.raises(
        DocumentMappingError, match="unsupported schema version"
    ):
        HOUSEHOLD_MAPPER.from_document(doc)


def test_duplicate_identifier_field() -> None:
    """R-BICEP: Error."""
    doc = Document(
        sample_id("household-1"),
        {
            "type": "household",
            "schema_version": 1,
            "household_id": sample_id("household-2"),
            "name": "Home",
        },
    )
    with pytest.raises(
        DocumentMappingError, match="identifier must be in the envelope"
    ):
        HOUSEHOLD_MAPPER.from_document(doc)


def test_invalid_domain_fields() -> None:
    """R-BICEP: Error."""
    doc = Document(
        sample_id("household-1"),
        {"type": "household", "schema_version": 1, "name": ""},
    )
    with pytest.raises(DocumentMappingError, match="invalid domain fields"):
        HOUSEHOLD_MAPPER.from_document(doc)


def test_unknown_domain_field() -> None:
    """R-BICEP: Error."""
    doc = Document(
        sample_id("household-1"),
        {
            "type": "household",
            "schema_version": 1,
            "name": "Home",
            "unexpected": "field",
        },
    )
    with pytest.raises(DocumentMappingError, match="invalid domain fields"):
        HOUSEHOLD_MAPPER.from_document(doc)


def test_invalid_document_envelope() -> None:
    """R-BICEP: Error."""
    with pytest.raises(DocumentMappingError, match="invalid document envelope"):
        HOUSEHOLD_MAPPER.to_document(
            Household(household_id=sample_id("household-1"), name="Home"),
            revision="",
        )


def test_mutated_model_fields() -> None:
    """R-BICEP: Error."""
    model = Activity(
        activity_id=sample_id("activity-1"),
        household_id=sample_id("household-1"),
        name="Reset",
    )
    model.space_ids.append("invalid/identifier")
    with pytest.raises(DocumentMappingError, match="invalid domain fields"):
        ACTIVITY_MAPPER.to_document(model)


def test_event_round_trip() -> None:
    """R-BICEP: Inverse."""
    event = example_event()
    document = EVENT_MAPPER.to_document(event)
    assert document.document_id == event.event_id
    assert document.revision is None
    assert document.data == {
        "type": "event",
        "schema_version": 1,
        "event_type": "observation",
        "event_pressure": "pending",
        "name": "Tap leaking",
        "description": None,
        "household_id": sample_id("household-1"),
        "space_id": None,
        "subject_id": sample_id("activity-1"),
        "linked_event_id": None,
        "occurrence_id": None,
        "created": "2027-01-01T10:30:00Z",
        "duration": None,
        "created_by": sample_id("member-1"),
        "member_id": None,
        "occurred": None,
        "effective_at": "2027-01-01T10:30:00.000000Z",
    }
    assert EVENT_MAPPER.from_document(document) == event


@pytest.mark.parametrize("version", [None, True, 1.0, "1", 2])
def test_unsupported_event_schema_version(version: JsonValue) -> None:
    """R-BICEP: Boundary."""
    document = EVENT_MAPPER.to_document(example_event())
    document.data["schema_version"] = version
    with pytest.raises(
        DocumentMappingError, match="unsupported schema version"
    ):
        EVENT_MAPPER.from_document(document)


def test_event_mapper_normalises_copied_timestamps() -> None:
    """R-BICEP: Boundary."""
    original = example_event()
    local = datetime(
        2026, 11, 1, 1, 30, tzinfo=ZoneInfo("America/New_York"), fold=1
    )
    copied = original.model_copy(update={"created": local, "occurred": local})
    document = EVENT_MAPPER.to_document(copied)
    assert document.data["created"] == "2026-11-01T06:30:00Z"
    assert document.data["occurred"] == "2026-11-01T06:30:00Z"


@pytest.mark.parametrize("identifier", [None, 123, [sample_id("household-1")]])
def test_non_string_identifier(identifier: object) -> None:
    """R-BICEP: Error."""
    model = Household(
        household_id=sample_id("household-1"), name="Home"
    ).model_copy(update={"household_id": identifier})
    with pytest.raises(
        DocumentMappingError, match="expected a string identifier"
    ):
        HOUSEHOLD_MAPPER.to_document(model)


def test_event_mapper_reads_offset_timestamp() -> None:
    """R-BICEP: Inverse."""
    event = example_event(
        created=datetime.fromisoformat("2026-11-01T06:30:00Z")
    )
    document = EVENT_MAPPER.to_document(event)
    document.data["created"] = "2026-11-01T01:30:00-05:00"
    assert EVENT_MAPPER.from_document(document) == event


@pytest.mark.parametrize(
    "effective_at",
    [None, "2027-01-01T10:30:00Z", "2027-01-01T10:30:00.000001Z", 42],
)
def test_event_mapper_rejects_invalid_effective_at(
    effective_at: JsonValue,
) -> None:
    """R-BICEP: Error."""
    document = EVENT_MAPPER.to_document(example_event())
    document.data["effective_at"] = effective_at
    with pytest.raises(
        DocumentMappingError, match="invalid effective timestamp"
    ):
        EVENT_MAPPER.from_document(document)


def test_event_mapper_requires_effective_at() -> None:
    """R-BICEP: Error."""
    document = EVENT_MAPPER.to_document(example_event())
    del document.data["effective_at"]
    with pytest.raises(
        DocumentMappingError, match="invalid effective timestamp"
    ):
        EVENT_MAPPER.from_document(document)


def test_event_effective_at_uses_occurrence() -> None:
    """R-BICEP: Right."""
    occurred = datetime.fromisoformat("2026-12-31T23:59:59.999999+01:00")
    document = EVENT_MAPPER.to_document(example_event(occurred=occurred))
    assert document.data["effective_at"] == "2026-12-31T22:59:59.999999Z"


def test_calendar_document_missing_created() -> None:
    """R-BICEP: Error."""
    entry = CalendarEntry.create(
        household_id=sample_id("household-1"),
        name="Visit",
        event_date="2027-01-02",
        duration="PT1H",
    )
    document = CALENDAR_MAPPER.to_document(entry)
    del document.data["created"]
    with pytest.raises(DocumentMappingError, match="missing created"):
        CALENDAR_MAPPER.from_document(document)
