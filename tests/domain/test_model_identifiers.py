"""Test identity generation, references and hydration in domain models."""

from datetime import UTC, datetime
from typing import Any

import pytest
from pydantic import ValidationError

from alder.domain.activity import Activity
from alder.domain.calendar import CalendarEntry
from alder.domain.event import Event
from alder.domain.household import Household, Space
from alder.domain.identifier import (
    IdentifierNamespace,
    generate_identifier,
    parse_identifier,
)
from alder.domain.membership import Member, Membership
from alder.domain.shared import IdentifiedModel
from tests.identifiers import sample_id

UUID4_VERSION = 4
HOUSEHOLD = sample_id("household-home")
MEMBER = sample_id("member-person")
SPACE = sample_id("space-kitchen")
EVENT = sample_id("event-prior")
OCCURRENCE = sample_id("occurrence-observation")

MODELS = [
    (Household, IdentifierNamespace.HOUSEHOLD, {"name": "Home"}),
    (Member, IdentifierNamespace.MEMBER, {"name": "Person"}),
    (
        Space,
        IdentifierNamespace.SPACE,
        {"household_id": HOUSEHOLD, "display_name": "Kitchen"},
    ),
    (
        Membership,
        IdentifierNamespace.MEMBERSHIP,
        {
            "household_id": HOUSEHOLD,
            "member_id": MEMBER,
            "membership_event": "membership.joined",
            "event_date": datetime(2027, 1, 1, tzinfo=UTC),
        },
    ),
    (
        Activity,
        IdentifierNamespace.ACTIVITY,
        {"household_id": HOUSEHOLD, "name": "Reset", "space_ids": [SPACE]},
    ),
    (
        CalendarEntry,
        IdentifierNamespace.CALENDAR,
        {
            "household_id": HOUSEHOLD,
            "name": "Visit",
            "space_ids": [SPACE],
            "event_date": "2027-01-02",
            "duration": "PT1H",
        },
    ),
    (
        Event,
        IdentifierNamespace.EVENT,
        {
            "household_id": HOUSEHOLD,
            "name": "Observation",
            "event_type": "observation",
            "event_pressure": "pending",
            "created_by": MEMBER,
            "space_id": SPACE,
            "subject_id": sample_id("activity-reset"),
            "linked_event_id": EVENT,
            "occurrence_id": OCCURRENCE,
            "member_id": MEMBER,
        },
    ),
]


CREATION_FIELDS = {model: fields for model, _, fields in MODELS}


@pytest.mark.parametrize(("model", "namespace", "fields"), MODELS)
def test_create_generates_v4(
    model: type[IdentifiedModel],
    namespace: IdentifierNamespace,
    fields: dict[str, Any],
) -> None:
    """R-BICEP: Right."""
    first = model.create(**fields)
    second = model.create(**fields)
    field = f"{namespace}_id"
    first_id = getattr(first, field)
    assert parse_identifier(first_id, namespace)[1].version == UUID4_VERSION
    assert first_id != getattr(second, field)


@pytest.mark.parametrize(("model", "namespace", "fields"), MODELS)
def test_hydration_requires_identity(
    model: type[IdentifiedModel],
    namespace: IdentifierNamespace,
    fields: dict[str, Any],
) -> None:
    """R-BICEP: Error."""
    with pytest.raises(ValidationError) as error:
        model.model_validate(fields)
    assert error.value.errors()[0]["loc"] == (f"{namespace}_id",)


@pytest.mark.parametrize(("model", "namespace", "fields"), MODELS)
def test_creation_rejects_supplied_identity(
    model: type[IdentifiedModel],
    namespace: IdentifierNamespace,
    fields: dict[str, Any],
) -> None:
    """R-BICEP: Error."""
    with pytest.raises(ValueError, match="Omit the primary identifier"):
        model.create(
            **fields, **{f"{namespace}_id": generate_identifier(namespace)}
        )


@pytest.mark.parametrize(("model", "namespace", "fields"), MODELS)
def test_identity_round_trip(
    model: type[IdentifiedModel],
    namespace: IdentifierNamespace,
    fields: dict[str, Any],
) -> None:
    """R-BICEP: Inverse."""
    original = model.create(**fields)
    assert model.model_validate_json(original.model_dump_json()) == original
    identifier = sample_id(f"{namespace}-fixture")
    fixture = model.model_validate({**fields, f"{namespace}_id": identifier})
    assert getattr(fixture, f"{namespace}_id") == identifier


@pytest.mark.parametrize(("model", "namespace", "fields"), MODELS)
@pytest.mark.parametrize("invalid", ["short", "other", "uppercase", "null"])
def test_invalid_identity(
    model: type[IdentifiedModel],
    namespace: IdentifierNamespace,
    fields: dict[str, Any],
    invalid: str,
) -> None:
    """R-BICEP: Error."""
    wrong_namespace = (
        IdentifierNamespace.MEMBER
        if namespace != IdentifierNamespace.MEMBER
        else IdentifierNamespace.HOUSEHOLD
    )
    value = {
        "short": f"{namespace}-1",
        "other": generate_identifier(wrong_namespace),
        "uppercase": generate_identifier(namespace).upper(),
        "null": None,
    }[invalid]
    with pytest.raises(ValidationError) as e:
        model.model_validate({**fields, f"{namespace}_id": value})
    assert e.value.errors()[0]["loc"] == (f"{namespace}_id",)


@pytest.mark.parametrize(
    ("model", "fields", "reference", "wrong"),
    [
        (model, fields, "household_id", MEMBER)
        for model, _, fields in MODELS
        if "household_id" in fields
    ]
    + [
        (Membership, CREATION_FIELDS[Membership], "member_id", HOUSEHOLD),
        (Activity, CREATION_FIELDS[Activity], "space_ids", [MEMBER]),
        (CalendarEntry, CREATION_FIELDS[CalendarEntry], "space_ids", [MEMBER]),
        (Event, CREATION_FIELDS[Event], "space_id", MEMBER),
        (Event, CREATION_FIELDS[Event], "subject_id", SPACE),
        (Event, CREATION_FIELDS[Event], "linked_event_id", OCCURRENCE),
        (Event, CREATION_FIELDS[Event], "occurrence_id", EVENT),
        (Event, CREATION_FIELDS[Event], "member_id", "system-fixtures"),
        (Event, CREATION_FIELDS[Event], "created_by", HOUSEHOLD),
        (Event, CREATION_FIELDS[Event], "created_by", "system-private-name"),
    ],
)
def test_reference_namespace(
    model: type[IdentifiedModel],
    fields: dict[str, Any],
    reference: str,
    wrong: object,
) -> None:
    """R-BICEP: Error."""
    with pytest.raises(ValidationError) as error:
        model.create(**{**fields, reference: wrong})
    assert error.value.errors()[0]["loc"][0] == reference


@pytest.mark.parametrize(
    "subject", [sample_id("activity-reset"), sample_id("calendar-visit")]
)
@pytest.mark.parametrize("actor", [MEMBER, "system-fixtures"])
def test_event_subject_and_actor(subject: str, actor: str) -> None:
    """R-BICEP: Right."""
    event = Event.create(
        **{**CREATION_FIELDS[Event], "subject_id": subject, "created_by": actor}
    )
    assert event.subject_id == subject
    assert event.created_by == actor


def test_events_share_occurrence() -> None:
    """R-BICEP: Right."""
    occurrence = generate_identifier(IdentifierNamespace.OCCURRENCE)
    first = Event.create(
        **{**CREATION_FIELDS[Event], "occurrence_id": occurrence}
    )
    second = Event.create(
        **{**CREATION_FIELDS[Event], "occurrence_id": occurrence}
    )
    assert first.occurrence_id == second.occurrence_id == occurrence
    assert first.event_id != second.event_id
