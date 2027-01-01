"""Test the event journal's validation and provider error paths."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from typing import get_type_hints
from unittest.mock import Mock

import pytest

from alder.domain.event import Event, EventPressure, EventType
from alder.domain.household import Household
from alder.persistence.client import DocumentClient
from alder.persistence.document import Document
from alder.persistence.errors import (
    DocumentConflictError,
    DocumentTransportError,
)
from alder.persistence.journal import EventJournal
from alder.persistence.mapping import EVENT_MAPPER, DocumentMappingError
from alder.persistence.memory import InMemoryDocumentClient
from alder.persistence.query import TimestampRange
from alder.persistence.stores import HouseholdStore
from tests.identifiers import sample_id
from tests.persistence.journal_contract import (
    BASELINE,
    HISTORY_END,
    HISTORY_START,
    example_event,
)


@pytest.fixture
def client() -> InMemoryDocumentClient:
    """Return an in-memory client with one household."""
    client = InMemoryDocumentClient()
    HouseholdStore(client).put(
        Household(household_id=sample_id("household-1"), name="Home")
    )
    return client


@pytest.mark.parametrize(
    "change",
    [
        {"event_id": sample_id("activity-1")},
        {"event_id": None},
        {"event_id": 123},
        {"schema_version": 2},
        {"event_type": EventType.CORRECTION},
        {"linked_event_id": sample_id("event-1")},
        {"duration": timedelta(seconds=-1)},
    ],
)
def test_invalid_event_is_not_written(
    client: InMemoryDocumentClient, change: dict[str, object]
) -> None:
    """R-BICEP: Error."""
    journal = EventJournal(client, sample_id("household-1"))
    with pytest.raises(DocumentMappingError):
        journal.append(example_event().model_copy(update=change))
    assert journal.list(since=HISTORY_START, before=HISTORY_END) == []


@pytest.mark.parametrize(
    ("since", "before"),
    [
        (datetime(2027, 1, 1), HISTORY_END),
        (HISTORY_START, datetime(2027, 1, 1)),
        (BASELINE, BASELINE - timedelta(seconds=1)),
    ],
)
def test_invalid_time_bounds(since: datetime, before: datetime) -> None:
    """R-BICEP: Boundary."""
    client = Mock(spec=DocumentClient)
    journal = EventJournal(client, sample_id("household-1"))
    with pytest.raises(
        ValueError, match="Timestamp must include a timezone|Time range"
    ):
        journal.list(since=since, before=before)
    client.query.assert_not_called()


def test_query_scope() -> None:
    """R-BICEP: Right."""
    client = Mock(spec=DocumentClient)
    client.query.return_value = []
    journal = EventJournal(client, sample_id("household-1"))
    assert (
        journal.list(
            since=HISTORY_START,
            before=HISTORY_END,
            subject_id=sample_id("calendar-1"),
            event_type=EventType.COMPLETION,
            event_pressure=EventPressure.RESOLVED,
        )
        == []
    )
    client.query.assert_called_once_with(
        {
            "type": "event",
            "household_id": sample_id("household-1"),
            "subject_id": sample_id("calendar-1"),
            "event_type": "completion",
            "event_pressure": "resolved",
        },
        interval=TimestampRange("effective_at", HISTORY_START, HISTORY_END),
    )


def test_corrupt_stored_event(client: InMemoryDocumentClient) -> None:
    """R-BICEP: Error."""
    document = EVENT_MAPPER.to_document(example_event())
    del document.data["created"]
    client.put(document)
    with pytest.raises(DocumentMappingError, match="missing created"):
        EventJournal(client, sample_id("household-1")).get(document.document_id)


def test_write_transport_failure(client: InMemoryDocumentClient) -> None:
    """R-BICEP: Error."""
    provider = Mock(spec=DocumentClient, wraps=client)
    provider.put.side_effect = DocumentTransportError("Connection lost")
    journal = EventJournal(provider, sample_id("household-1"))
    event = example_event()
    with pytest.raises(DocumentTransportError):
        journal.append(event)
    provider.put.assert_called_once_with(EVENT_MAPPER.to_document(event))


def test_lost_write_response(client: InMemoryDocumentClient) -> None:
    """R-BICEP: Error."""
    fields = example_event().model_dump(exclude={"event_id"})
    event = Event.create(**fields)
    provider = Mock(spec=DocumentClient, wraps=client)

    def lost_response(document: Document) -> None:
        client.put(document)
        raise DocumentTransportError("Connection lost")

    provider.put.side_effect = lost_response
    with pytest.raises(DocumentTransportError):
        EventJournal(provider, sample_id("household-1")).append(event)
    original = client.get(event.event_id)
    assert EventJournal(client, sample_id("household-1")).append(event) == event
    assert client.get(event.event_id) == original


def test_concurrent_matching_retry(client: InMemoryDocumentClient) -> None:
    """R-BICEP: Right."""
    event = example_event()
    journal = EventJournal(client, sample_id("household-1"))
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(journal.append, [event, event]))
    assert results == [event, event]
    assert journal.list(since=HISTORY_START, before=HISTORY_END) == [event]


def test_concurrent_conflicting_retry(client: InMemoryDocumentClient) -> None:
    """R-BICEP: Right."""
    event = example_event()
    changed = event.model_copy(update={"name": "Other observation"})
    journal = EventJournal(client, sample_id("household-1"))
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [
            pool.submit(journal.append, entry) for entry in (event, changed)
        ]
    winners = [
        future.result() for future in futures if future.exception() is None
    ]
    errors = [
        future.exception()
        for future in futures
        if future.exception() is not None
    ]
    assert len(winners) == 1
    assert len(errors) == 1
    assert isinstance(errors[0], DocumentConflictError)
    assert journal.list(since=HISTORY_START, before=HISTORY_END) == winners


def test_conflict_without_existing_event(
    client: InMemoryDocumentClient,
) -> None:
    """R-BICEP: Error."""
    provider = Mock(spec=DocumentClient, wraps=client)
    provider.put.side_effect = DocumentConflictError(sample_id("event-1"))
    with pytest.raises(DocumentConflictError):
        EventJournal(provider, sample_id("household-1")).append(example_event())


def test_read_transport_failure() -> None:
    """R-BICEP: Error."""
    provider = Mock(spec=DocumentClient)
    provider.get.side_effect = DocumentTransportError("Unavailable")
    with pytest.raises(DocumentTransportError):
        EventJournal(provider, sample_id("household-1")).get(
            sample_id("event-1")
        )


def test_query_transport_failure() -> None:
    """R-BICEP: Error."""
    provider = Mock(spec=DocumentClient)
    provider.query.side_effect = DocumentTransportError("Unavailable")
    with pytest.raises(DocumentTransportError):
        EventJournal(provider, sample_id("household-1")).list(
            since=HISTORY_START, before=HISTORY_END
        )


def test_only_selected_documents_are_hydrated(
    client: InMemoryDocumentClient,
) -> None:
    """R-BICEP: Cross-check."""
    target = example_event()
    journal = EventJournal(client, sample_id("household-1"))
    journal.append(target)
    old = example_event(
        sample_id("event-old"), occurred=BASELINE - timedelta(days=2)
    )
    # The event lies outside the requested interval.
    # Its invalid domain name would fail mapping if the journal hydrated it.
    corrupt = EVENT_MAPPER.to_document(old)
    corrupt.data["name"] = ""
    client.put(corrupt)
    recorded = Mock(spec=DocumentClient, wraps=client)
    assert EventJournal(recorded, sample_id("household-1")).list(
        since=BASELINE, before=HISTORY_END
    ) == [target]
    recorded.query.assert_called_once_with(
        {"type": "event", "household_id": sample_id("household-1")},
        interval=TimestampRange("effective_at", BASELINE, HISTORY_END),
    )
    recorded.get.assert_not_called()
    recorded.fetch.assert_not_called()


def test_journal_list_return_annotation() -> None:
    """R-BICEP: Right."""
    assert get_type_hints(EventJournal.list)["return"] == list[Event]
