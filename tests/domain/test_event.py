"""Test the methods in the event module."""

from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest
from freezegun import freeze_time
from pydantic import ValidationError

from alder.domain.event import Event, EventPressure, EventType
from tests.identifiers import sample_id


@pytest.fixture
def event() -> dict:
    """Return a min-spec event dict."""
    return {
        "event_id": sample_id("event-1"),
        "event_type": EventType.SYSTEM,
        "event_pressure": EventPressure.NEUTRAL,
        "name": "Test Event",
        "household_id": sample_id("household-1"),
        "created_by": "system-fixtures",
    }


@freeze_time("2024-01-01T120000Z")
class TestEvent:
    """Test the Event model."""

    def test_event_min_spec(self, event: dict) -> None:
        """R-BICEP: Right."""
        e = Event(**event)
        assert e.event_id == sample_id("event-1")
        assert e.event_type == EventType.SYSTEM
        assert e.event_pressure == EventPressure.NEUTRAL
        assert e.name == "Test Event"
        assert e.household_id == sample_id("household-1")
        assert e.created_by == "system-fixtures"

    @pytest.mark.parametrize(
        ("event_type", "event_pressure"),
        [
            pytest.param(
                EventType.SYSTEM,
                EventPressure.NEUTRAL,
                id="system event, neutral pressure",
            ),
            pytest.param(
                EventType.EVENT,
                EventPressure.RESOLVED,
                id="event event, resolved pressure",
            ),
            pytest.param(
                EventType.CORRECTION,
                EventPressure.RESOLVED,
                id="correction event, resolved pressure",
            ),
            pytest.param(
                EventType.OBSERVATION,
                EventPressure.PENDING,
                id="observation event, pending pressure",
            ),
            pytest.param(
                EventType.OBSERVATION,
                EventPressure.OPPORTUNITY,
                id="observation event, opportunity pressure",
            ),
            pytest.param(
                EventType.CALENDAR,
                EventPressure.PENDING,
                id="calendar event, pending pressure",
            ),
            pytest.param(
                EventType.EVENT,
                EventPressure.NEUTRAL,
                id="event event, neutral pressure",
            ),
            pytest.param(
                EventType.ACTIVITY,
                EventPressure.PENDING,
                id="activity event, pending pressure",
            ),
            pytest.param(
                EventType.CALENDAR,
                EventPressure.EPHEMERAL,
                id="calendar event, ephemeral pressure",
            ),
            pytest.param(
                EventType.ACTIVITY,
                EventPressure.RECURRING,
                id="activity event, recurring pressure",
            ),
            pytest.param(
                EventType.COMPLETION,
                EventPressure.RESOLVED,
                id="completion event, resolved pressure",
            ),
            pytest.param(
                EventType.OBSERVATION,
                EventPressure.EPHEMERAL,
                id="observation event, ephemeral pressure",
            ),
        ],
    )
    def test_event_types_and_pressures(
        self, event: dict, event_type: EventType, event_pressure: EventPressure
    ) -> None:
        """R-BICEP: Right."""
        event["event_type"] = event_type
        event["event_pressure"] = event_pressure
        if event_type == EventType.CORRECTION:
            event["linked_event_id"] = sample_id("event-1-linked")
        e = Event(**event)
        assert e.event_type == event_type
        assert e.event_pressure == event_pressure

    @pytest.mark.parametrize(
        ("name", "description"),
        [
            pytest.param(
                "Badger",
                "mushroom, mushroom.",
                id="valid name and description",
            ),
            pytest.param(
                "Badger",
                None,
                id="valid name and null description",
            ),
        ],
    )
    def test_event_name_and_description(
        self, event: dict, name: str, description: str
    ) -> None:
        """R-BICEP: Right."""
        event["name"] = name
        event["description"] = description
        e = Event(**event)
        assert e.name == name
        assert e.description == description

    @pytest.mark.parametrize(
        "description",
        [
            pytest.param(
                "   ",
                id="whitespace description should default to None",
            ),
            pytest.param(
                "",
                id="empty description should default to None",
            ),
            pytest.param(
                None,
                id="None description should default to None",
            ),
        ],
    )
    def test_event_description_boundary(
        self, event: dict, description: str
    ) -> None:
        """R-BICEP: Boundary."""
        event["description"] = description
        e = Event(**event)
        assert e.description is None

    @pytest.mark.parametrize(
        "household_id",
        [
            pytest.param(
                "   ",
                id="whitespace household_id should raise ValidationError",
            ),
            pytest.param(
                "",
                id="empty household_id should raise ValidationError",
            ),
            pytest.param(
                None,
                id="None household_id should raise ValidationError",
            ),
        ],
    )
    def test_event_household_id_boundary(
        self, event: dict, household_id: str | None
    ) -> None:
        """R-BICEP: Boundary."""
        event["household_id"] = household_id
        with pytest.raises(ValidationError):
            Event(**event)

    @pytest.mark.parametrize(
        ("additional_fields", "expected_values"),
        [
            pytest.param(
                {
                    "space_id": sample_id("space-1"),
                    "subject_id": sample_id("activity-1"),
                    "linked_event_id": sample_id("event-1-linked"),
                    "occurrence_id": sample_id("occurrence-1"),
                    "member_id": sample_id("member-1"),
                },
                {
                    "space_id": sample_id("space-1"),
                    "subject_id": sample_id("activity-1"),
                    "linked_event_id": sample_id("event-1-linked"),
                    "occurrence_id": sample_id("occurrence-1"),
                    "member_id": sample_id("member-1"),
                },
                id="all optional fields provided",
            ),
            pytest.param(
                {
                    "space_id": sample_id("space-65jx7i"),
                },
                {
                    "space_id": sample_id("space-65jx7i"),
                    "subject_id": None,
                    "linked_event_id": None,
                    "occurrence_id": None,
                    "member_id": None,
                },
                id="only space_id provided",
            ),
            pytest.param(
                {
                    "subject_id": sample_id("activity-65jx7i"),
                },
                {
                    "space_id": None,
                    "subject_id": sample_id("activity-65jx7i"),
                    "linked_event_id": None,
                    "occurrence_id": None,
                    "member_id": None,
                },
                id="only subject_id provided",
            ),
            pytest.param(
                {
                    "linked_event_id": sample_id("event-65jx7i-linked"),
                    "subject_id": sample_id("activity-x63n7"),
                },
                {
                    "space_id": None,
                    "subject_id": sample_id("activity-x63n7"),
                    "linked_event_id": sample_id("event-65jx7i-linked"),
                    "occurrence_id": None,
                    "member_id": None,
                },
                id="linked_event_id and subject_id provided",
            ),
        ],
    )
    def test_event_optional_fields(
        self, event: dict, additional_fields: dict, expected_values: dict
    ) -> None:
        """R-BICEP: Right."""
        event.update(additional_fields)
        e = Event(**event)
        for field, expected_value in expected_values.items():
            assert getattr(e, field) == expected_value

    @pytest.mark.parametrize(
        ("field_name", "field_value"),
        [
            pytest.param(
                "space_id",
                "   ",
                id="whitespace space_id should be None",
            ),
            pytest.param(
                "space_id",
                "",
                id="empty space_id should be None",
            ),
            pytest.param(
                "subject_id",
                "   ",
                id="whitespace subject_id should be None",
            ),
            pytest.param(
                "subject_id",
                "",
                id="empty subject_id should be None",
            ),
            pytest.param(
                "linked_event_id",
                "   ",
                id="whitespace linked_event_id should be None",
            ),
            pytest.param(
                "linked_event_id",
                "",
                id="empty linked_event_id should be None",
            ),
            pytest.param(
                "occurrence_id",
                "   ",
                id="whitespace occurrence_id should be None",
            ),
            pytest.param(
                "occurrence_id",
                "",
                id="empty occurrence_id should be None",
            ),
            pytest.param(
                "member_id",
                "   ",
                id="whitespace member_id should be None",
            ),
            pytest.param(
                "member_id",
                "",
                id="empty member_id should be None",
            ),
        ],
    )
    def test_event_optional_fields_boundary(
        self, event: dict, field_name: str, field_value: str
    ) -> None:
        """R-BICEP: Boundary."""
        event[field_name] = field_value
        e = Event(**event)
        assert getattr(e, field_name) is None

    def test_event_created(self, event: dict) -> None:
        """R-BICEP: Right."""
        e = Event(**event)
        assert e.created == datetime.fromisoformat("2024-01-01T12:00:00+00:00")

    @pytest.mark.parametrize(
        ("duration", "expected_duration"),
        [
            pytest.param(
                timedelta(minutes=30),
                timedelta(minutes=30),
                id="valid duration",
            ),
            pytest.param(
                None,
                None,
                id="None duration",
            ),
            pytest.param(
                "PT30M",
                timedelta(minutes=30),
                id="valid ISO 8601 duration string",
            ),
        ],
    )
    def test_event_duration(
        self,
        event: dict,
        duration: timedelta | str | None,
        expected_duration: timedelta | None,
    ) -> None:
        """R-BICEP: Right."""
        event["duration"] = duration
        e = Event(**event)
        assert e.duration == expected_duration

    @pytest.mark.parametrize(
        "occurred",
        [
            pytest.param(
                datetime.fromisoformat("2024-01-01T12:00:00+00:00"),
                id="occurred same as created",
            ),
            pytest.param(
                datetime.fromisoformat("2042-01-02T12:23:20+00:00"),
                id="occurred in the future",
            ),
            pytest.param(
                datetime.fromisoformat("1920-12-31T13:24:00+00:00"),
                id="occurred in the past",
            ),
            pytest.param(
                None,
                id="occurred is None",
            ),
        ],
    )
    def test_event_occurred(
        self,
        event: dict,
        occurred: datetime | None,
    ) -> None:
        """R-BICEP: Right."""
        event["occurred"] = occurred
        e = Event(**event)
        assert e.occurred == occurred

    @pytest.mark.parametrize(
        "value",
        [
            pytest.param(
                "2024-01-01T12:00:00",
                id="naive datetime string",
            ),
        ],
    )
    def test_datetime_fields_are_tz_aware(
        self,
        event: dict,
        value: str,
    ) -> None:
        """R-BICEP: Boundary."""
        event["created"] = value
        with pytest.raises(ValidationError):
            Event(**event)

    def test_event_immutability(self, event: dict) -> None:
        """R-BICEP: Right."""
        e = Event(**event)
        with pytest.raises(ValidationError):
            e.event_id = "new-event-id"
        with pytest.raises(ValidationError):
            e.event_type = EventType.EVENT
        with pytest.raises(ValidationError):
            e.event_pressure = EventPressure.RESOLVED

    def test_event_linked_event_cannot_reference_self(
        self,
        event: dict,
    ) -> None:
        """R-BICEP: Boundary."""
        event["linked_event_id"] = event["event_id"]
        with pytest.raises(ValidationError):
            Event(**event)

    def test_event_correction_must_have_linked_event_id(
        self,
        event: dict,
    ) -> None:
        """R-BICEP: Boundary."""
        event["event_type"] = EventType.CORRECTION
        event["linked_event_id"] = None
        with pytest.raises(ValidationError):
            Event(**event)


@pytest.mark.parametrize(("fold", "hour"), [(0, 5), (1, 6)])
def test_event_timestamps_normalised(event: dict, fold: int, hour: int) -> None:
    """R-BICEP: Boundary."""
    local = datetime(
        2026, 11, 1, 1, 30, tzinfo=ZoneInfo("America/New_York"), fold=fold
    )
    e = Event(**event, created=local, occurred=local)
    expected = datetime(2026, 11, 1, hour, 30, tzinfo=UTC)
    assert e.created == expected
    assert e.occurred == expected
    assert e.created.tzinfo is UTC
    assert e.occurred.tzinfo is UTC
