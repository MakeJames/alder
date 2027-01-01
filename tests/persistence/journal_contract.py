"""Shared event journal tests for document client implementations."""

from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from alder.domain.event import Event, EventPressure, EventType
from alder.domain.household import Household
from alder.persistence.client import DocumentClient
from alder.persistence.errors import (
    DocumentConflictError,
    DocumentNotFoundError,
)
from alder.persistence.journal import EventJournal
from alder.persistence.stores import HouseholdStore
from tests.identifiers import sample_id

BASELINE = datetime(2027, 1, 1, 10, 30, tzinfo=UTC)
HISTORY_START = datetime(2026, 1, 1, tzinfo=UTC)
HISTORY_END = datetime(2027, 2, 1, tzinfo=UTC)


def example_event(
    identifier: str = sample_id("event-1"),
    household_id: str = sample_id("household-1"),
    *,
    subject_id: str | None = sample_id("activity-1"),
    created: datetime = BASELINE,
    occurred: datetime | None = None,
) -> Event:
    """Create a recorded event for the contract tests."""
    return Event(
        event_id=identifier,
        household_id=household_id,
        event_type=EventType.OBSERVATION,
        event_pressure=EventPressure.PENDING,
        name="Tap leaking",
        created_by=sample_id("member-1"),
        subject_id=subject_id,
        created=created,
        occurred=occurred,
    )


class EventJournalContract:
    """Run the journal contract using a fresh document client fixture."""

    @pytest.fixture
    def journal(self, client: DocumentClient) -> EventJournal:
        """Create two households and return the first journal."""
        for household_id in (
            sample_id("household-1"),
            sample_id("household-2"),
        ):
            HouseholdStore(client).put(
                Household(household_id=household_id, name=household_id)
            )
        return EventJournal(client, sample_id("household-1"))

    def test_event_round_trip(self, journal: EventJournal) -> None:
        """R-BICEP: Inverse."""
        event = example_event()
        assert journal.append(event) == event
        assert journal.get(event.event_id) == event

    def test_matching_retry(
        self, client: DocumentClient, journal: EventJournal
    ) -> None:
        """R-BICEP: Right."""
        event = example_event()
        journal.append(event)
        original = client.get(event.event_id)
        retry = Event.model_validate_json(event.model_dump_json())
        assert journal.append(retry) == event
        assert client.get(event.event_id) == original

    def test_conflicting_retry(
        self, client: DocumentClient, journal: EventJournal
    ) -> None:
        """R-BICEP: Error."""
        event = example_event()
        journal.append(event)
        original = client.get(event.event_id)
        with pytest.raises(DocumentConflictError):
            journal.append(event.model_copy(update={"name": "Tap repaired"}))
        assert client.get(event.event_id) == original

    def test_retry_with_different_creation_timestamp(
        self, journal: EventJournal
    ) -> None:
        """R-BICEP: Error."""
        event = example_event()
        journal.append(event)
        with pytest.raises(DocumentConflictError):
            journal.append(
                event.model_copy(
                    update={"created": BASELINE + timedelta(seconds=1)}
                )
            )

    def test_out_of_order_correction(
        self, client: DocumentClient, journal: EventJournal
    ) -> None:
        """R-BICEP: Right."""
        event = example_event()
        correction = event.model_copy(
            update={
                "event_id": sample_id("event-2"),
                "event_type": EventType.CORRECTION,
                "event_pressure": EventPressure.RESOLVED,
                "linked_event_id": event.event_id,
                "created": BASELINE + timedelta(hours=1),
            }
        )
        journal.append(correction)
        journal.append(event)
        assert journal.list(since=HISTORY_START, before=HISTORY_END) == [
            event,
            correction,
        ]
        assert journal.get(event.event_id) == event
        assert {doc.document_id for doc in client.query({"type": "event"})} == {
            event.event_id,
            correction.event_id,
        }

    def test_shared_visibility(
        self, client: DocumentClient, journal: EventJournal
    ) -> None:
        """R-BICEP: Right."""
        first = example_event()
        second = example_event(sample_id("event-2")).model_copy(
            update={"created_by": sample_id("member-2")}
        )
        shared = EventJournal(client, sample_id("household-1"))
        journal.append(first)
        shared.append(second)
        expected = sorted([first, second], key=lambda event: event.event_id)
        assert journal.list(since=HISTORY_START, before=HISTORY_END) == expected
        assert shared.list(since=HISTORY_START, before=HISTORY_END) == expected

    def test_household_isolation(
        self, client: DocumentClient, journal: EventJournal
    ) -> None:
        """R-BICEP: Right."""
        first = example_event()
        other = example_event(sample_id("event-2"), sample_id("household-2"))
        journal.append(first)
        EventJournal(client, sample_id("household-2")).append(other)
        assert journal.list(
            since=HISTORY_START,
            before=HISTORY_END,
            subject_id=sample_id("activity-1"),
        ) == [first]
        with pytest.raises(DocumentNotFoundError):
            journal.get(other.event_id)

    def test_cross_household_append(self, journal: EventJournal) -> None:
        """R-BICEP: Error."""
        with pytest.raises(ValueError, match="another household"):
            journal.append(example_event(household_id=sample_id("household-2")))

    def test_cross_household_duplicate(
        self, client: DocumentClient, journal: EventJournal
    ) -> None:
        """R-BICEP: Error."""
        event = example_event()
        journal.append(event)
        original = client.get(event.event_id)
        other = EventJournal(client, sample_id("household-2"))
        with pytest.raises(DocumentConflictError):
            other.append(example_event(household_id=sample_id("household-2")))
        assert client.get(event.event_id) == original

    def test_missing_household(self, client: DocumentClient) -> None:
        """R-BICEP: Error."""
        with pytest.raises(DocumentNotFoundError):
            EventJournal(client, sample_id("household-1")).append(
                example_event()
            )
        assert not client.check(sample_id("event-1"))

    def test_missing_event(self, journal: EventJournal) -> None:
        """R-BICEP: Error."""
        with pytest.raises(DocumentNotFoundError):
            journal.get(sample_id("event-absent"))

    def test_empty_journal(self, journal: EventJournal) -> None:
        """R-BICEP: Boundary."""
        assert journal.list(since=HISTORY_START, before=HISTORY_END) == []

    def test_subject_filter(self, journal: EventJournal) -> None:
        """R-BICEP: Right."""
        target = example_event()
        journal.append(target)
        journal.append(
            example_event(
                sample_id("event-2"), subject_id=sample_id("calendar-1")
            )
        )
        journal.append(example_event(sample_id("event-3"), subject_id=None))
        assert journal.list(
            since=HISTORY_START,
            before=HISTORY_END,
            subject_id=sample_id("activity-1"),
        ) == [target]
        assert (
            journal.list(
                since=HISTORY_START,
                before=HISTORY_END,
                subject_id=sample_id("activity-absent"),
            )
            == []
        )

    def test_effective_order(self, journal: EventJournal) -> None:
        """R-BICEP: Right."""
        earlier = example_event(
            sample_id("event-3"), occurred=BASELINE - timedelta(days=30)
        )
        same_time_a = example_event(sample_id("event-1"))
        same_time_b = example_event(sample_id("event-2"))
        for event in (same_time_b, same_time_a, earlier):
            journal.append(event)
        assert journal.list(since=HISTORY_START, before=HISTORY_END) == [
            earlier,
            *sorted(
                [same_time_a, same_time_b], key=lambda event: event.event_id
            ),
        ]

    def test_time_bounds(self, journal: EventJournal) -> None:
        """R-BICEP: Boundary."""
        prior = example_event(
            sample_id("event-1"), occurred=BASELINE - timedelta(seconds=1)
        )
        start = example_event(sample_id("event-2"))
        end = example_event(
            sample_id("event-3"), created=BASELINE + timedelta(hours=1)
        )
        for event in (end, prior, start):
            journal.append(event)
        assert journal.list(since=BASELINE, before=end.created) == [start]
        assert journal.list(since=HISTORY_START, before=BASELINE) == [prior]
        assert journal.list(since=end.created, before=HISTORY_END) == [end]
        assert journal.list(since=BASELINE, before=BASELINE) == []

    def test_timezone_order(self, journal: EventJournal) -> None:
        """R-BICEP: Cross-check."""
        earlier = example_event(
            sample_id("event-2"),
            occurred=datetime.fromisoformat("2027-01-01T11:00:00+02:00"),
        )
        later = example_event(sample_id("event-1"))
        journal.append(later)
        journal.append(earlier)
        assert journal.list(since=HISTORY_START, before=BASELINE) == [earlier]
        assert journal.list(since=HISTORY_START, before=HISTORY_END) == [
            earlier,
            later,
        ]

    def test_subject_and_time_filter(self, journal: EventJournal) -> None:
        """R-BICEP: Right."""
        target = example_event()
        older = example_event(
            sample_id("event-2"), occurred=BASELINE - timedelta(days=1)
        )
        different_subject = example_event(
            sample_id("event-3"), subject_id=sample_id("calendar-1")
        )
        for event in (older, different_subject, target):
            journal.append(event)
        assert journal.list(
            subject_id=sample_id("activity-1"),
            since=BASELINE,
            before=HISTORY_END,
        ) == [target]

    def test_dst_overlap_round_trip_and_retry(
        self, client: DocumentClient, journal: EventJournal
    ) -> None:
        """R-BICEP: Inverse."""
        zone = ZoneInfo("America/New_York")
        first = datetime(2026, 11, 1, 1, 30, tzinfo=zone, fold=0)
        second = datetime(2026, 11, 1, 1, 30, tzinfo=zone, fold=1)
        event = example_event(created=second, occurred=first)
        persisted = journal.append(event)
        assert persisted == event
        original = client.get(event.event_id)
        assert original.data["created"] == "2026-11-01T06:30:00Z"
        assert original.data["occurred"] == "2026-11-01T05:30:00Z"
        assert journal.append(event) == persisted
        assert client.get(event.event_id) == original

    def test_dst_overlap_different_instants_conflict(
        self, journal: EventJournal
    ) -> None:
        """R-BICEP: Error."""
        zone = ZoneInfo("America/New_York")
        first = datetime(2026, 11, 1, 1, 30, tzinfo=zone, fold=0)
        second = datetime(2026, 11, 1, 1, 30, tzinfo=zone, fold=1)
        original = example_event(occurred=first)
        journal.append(original)
        with pytest.raises(DocumentConflictError):
            journal.append(example_event(occurred=second))
        assert journal.get(original.event_id) == original

    def test_dst_overlap_interval(self, journal: EventJournal) -> None:
        """R-BICEP: Boundary."""
        zone = ZoneInfo("America/New_York")
        since = datetime(2026, 11, 1, 1, 45, tzinfo=zone, fold=0)
        before = datetime(2026, 11, 1, 1, 15, tzinfo=zone, fold=1)
        start = example_event(sample_id("event-1"), occurred=since)
        inside = example_event(
            sample_id("event-2"),
            occurred=datetime(2026, 11, 1, 1, 0, tzinfo=zone, fold=1),
        )
        end = example_event(sample_id("event-3"), occurred=before)
        for event in (end, inside, start):
            journal.append(event)
        assert journal.list(since=since, before=before) == [start, inside]

    def test_dst_overlap_reversed_interval(self, journal: EventJournal) -> None:
        """R-BICEP: Error."""
        zone = ZoneInfo("America/New_York")
        since = datetime(2026, 11, 1, 1, 15, tzinfo=zone, fold=1)
        before = datetime(2026, 11, 1, 1, 45, tzinfo=zone, fold=0)
        with pytest.raises(ValueError, match="Time range is reversed"):
            journal.list(since=since, before=before)

    def test_event_type_filter(self, journal: EventJournal) -> None:
        """R-BICEP: Right."""
        observation = example_event()
        completion = example_event(sample_id("event-2")).model_copy(
            update={"event_type": EventType.COMPLETION}
        )
        journal.append(observation)
        journal.append(completion)
        assert journal.list(
            since=HISTORY_START,
            before=HISTORY_END,
            event_type=EventType.COMPLETION,
        ) == [completion]

    def test_event_pressure_filter(self, journal: EventJournal) -> None:
        """R-BICEP: Right."""
        pending = example_event()
        resolved = example_event(sample_id("event-2")).model_copy(
            update={"event_pressure": EventPressure.RESOLVED}
        )
        journal.append(pending)
        journal.append(resolved)
        assert journal.list(
            since=HISTORY_START,
            before=HISTORY_END,
            event_pressure=EventPressure.RESOLVED,
        ) == [resolved]

    def test_combined_filters(self, journal: EventJournal) -> None:
        """R-BICEP: Right."""
        target = example_event()
        other_type = example_event(sample_id("event-2")).model_copy(
            update={"event_type": EventType.COMPLETION}
        )
        other_pressure = example_event(sample_id("event-3")).model_copy(
            update={"event_pressure": EventPressure.RESOLVED}
        )
        other_subject = example_event(
            sample_id("event-4"), subject_id=sample_id("calendar-1")
        )
        older = example_event(
            sample_id("event-5"), occurred=BASELINE - timedelta(days=1)
        )
        for event in (target, other_type, other_pressure, other_subject, older):
            journal.append(event)
        assert journal.list(
            since=BASELINE,
            before=HISTORY_END,
            subject_id=sample_id("activity-1"),
            event_type=EventType.OBSERVATION,
            event_pressure=EventPressure.PENDING,
        ) == [target]
