"""Test the methods of the Calendar module."""

from datetime import UTC, date, datetime, time, timedelta

import pytest
from freezegun import freeze_time
from pydantic import ValidationError

from alder.domain.calendar import CalendarEntry
from tests.identifiers import sample_id


@pytest.fixture
def calendar_entry() -> dict:
    """Return a sample calendar entry."""
    return {
        "calendar_id": sample_id("calendar-1"),
        "household_id": sample_id("household-1"),
        "name": "Birthday Party",
        "description": "A fun birthday party for the whole family.",
        "duration": "01:00:00",
        "event_date": "2024-06-15",
    }


@freeze_time("2024-06-01")
class TestCalendarEntry:
    """Test the CalendarEntry model."""

    def test_calendar_entry_creation(self, calendar_entry: dict) -> None:
        """R-BICEP: Right."""
        entry = CalendarEntry(**calendar_entry)
        assert entry.calendar_id == sample_id("calendar-1")
        assert entry.household_id == sample_id("household-1")
        assert entry.name == "Birthday Party"
        assert entry.description == "A fun birthday party for the whole family."
        assert entry.duration == timedelta(hours=1)
        assert entry.event_date.isoformat() == "2024-06-15"
        assert entry.created.isoformat() == "2024-06-01T00:00:00+00:00"

    @pytest.mark.parametrize(
        "space_ids",
        [
            ([sample_id("space-1"), sample_id("space-2")]),
            ([sample_id("space-1")]),
            ([]),
        ],
    )
    def test_space_ids(
        self, calendar_entry: dict, space_ids: list[str]
    ) -> None:
        """R-BICEP: Right."""
        calendar_entry["space_ids"] = space_ids
        entry = CalendarEntry(**calendar_entry)
        assert entry.space_ids == space_ids

    @pytest.mark.parametrize(
        ("duration", "expected_duration"),
        [
            pytest.param(
                "01:00:00",
                timedelta(hours=1),
                id="1 hour",
            ),
            pytest.param(
                "00:30:00",
                timedelta(minutes=30),
                id="30 minutes",
            ),
            pytest.param(
                "00:00:01",
                timedelta(seconds=1),
                id="1 second",
            ),
            pytest.param(
                "P1DT2H",
                timedelta(days=1, hours=2),
                id="1 day 2 hours",
            ),
        ],
    )
    def test_duration(
        self,
        calendar_entry: dict,
        duration: str,
        expected_duration: timedelta,
    ) -> None:
        """R-BICEP: Right."""
        calendar_entry["duration"] = duration
        entry = CalendarEntry(**calendar_entry)
        assert entry.duration == expected_duration

    # test the event date and time fields
    @pytest.mark.parametrize(
        ("event_date", "event_time"),
        [
            pytest.param(
                "2024-06-15",
                "14:30:00",
                id="with event time",
            ),
            pytest.param(
                "2024-06-15",
                None,
                id="without event time",
            ),
        ],
    )
    def test_event_date_and_time(
        self,
        calendar_entry: dict,
        event_date: str,
        event_time: str | None,
    ) -> None:
        """R-BICEP: Right."""
        calendar_entry["event_date"] = event_date
        calendar_entry["event_time"] = event_time
        entry = CalendarEntry(**calendar_entry)
        assert entry.event_date.isoformat() == event_date
        if event_time is not None:
            assert entry.event_time == time.fromisoformat(event_time)
        else:
            assert entry.event_time is None

    def test_mutability_of_event_date_and_time(
        self, calendar_entry: dict
    ) -> None:
        """R-BICEP: Right."""
        entry = CalendarEntry(**calendar_entry)
        new_event_date = "2024-06-20"
        new_event_time = "16:00:00"
        entry.event_date = date.fromisoformat(new_event_date)
        entry.event_time = time.fromisoformat(new_event_time)
        assert entry.event_date.isoformat() == new_event_date
        assert entry.event_time.isoformat() == new_event_time

    def test_immutability_of_calendar_id_and_created_time(
        self, calendar_entry: dict
    ) -> None:
        """R-BICEP: Right."""
        entry = CalendarEntry(**calendar_entry)
        with pytest.raises(ValidationError):
            entry.calendar_id = "new-calendar-id"

        with pytest.raises(ValidationError):
            entry.created = entry.created + timedelta(days=1)

    @pytest.mark.parametrize(
        ("window", "expected_window"),
        [
            pytest.param(
                ("00:30:00", "01:00:00"),
                (timedelta(minutes=30), timedelta(hours=1)),
                id="with preparation and recovery windows",
            ),
            pytest.param(
                (None, None),
                None,
                id="without preparation and recovery windows",
            ),
            pytest.param(
                ("00:15:00", None),
                (timedelta(minutes=15), None),
                id="with preparation window only",
            ),
            pytest.param(
                (None, "00:45:00"),
                (None, timedelta(minutes=45)),
                id="with recovery window only",
            ),
        ],
    )
    def test_preparation_and_recovery_windows(
        self,
        calendar_entry: dict,
        window: tuple[str, str] | None,
        expected_window: tuple[timedelta, timedelta] | None,
    ) -> None:
        """R-BICEP: Right."""
        if window is not None:
            preparation_window, recovery_window = window
            calendar_entry["preparation_window"] = preparation_window
            calendar_entry["recovery_window"] = recovery_window

        entry = CalendarEntry(**calendar_entry)

        if expected_window is not None:
            expected_preparation_window, expected_recovery_window = (
                expected_window
            )
            assert entry.preparation_window == expected_preparation_window
            assert entry.recovery_window == expected_recovery_window
        else:
            assert entry.preparation_window is None
            assert entry.recovery_window is None


def test_calendar_created_normalised(calendar_entry: dict) -> None:
    """R-BICEP: Right."""
    calendar_entry["created"] = "2024-06-01T00:30:00+02:00"
    entry = CalendarEntry(**calendar_entry)
    assert entry.created == datetime(2024, 5, 31, 22, 30, tzinfo=UTC)
    assert entry.created.tzinfo is UTC
    assert entry.event_date == date(2024, 6, 15)
