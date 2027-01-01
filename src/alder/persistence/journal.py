"""Append-only storage for household events."""

import builtins
from datetime import datetime

import structlog

from alder.domain.event import Event, EventPressure, EventType
from alder.persistence.client import DocumentClient
from alder.persistence.document import Document
from alder.persistence.errors import (
    DocumentConflictError,
    DocumentNotFoundError,
)
from alder.persistence.mapping import EVENT_MAPPER, DocumentMappingError
from alder.persistence.query import TimestampRange
from alder.persistence.stores import HouseholdStore

log = structlog.get_logger(__name__)


class EventJournal:
    """Persist and retrieve immutable events for one household.

    Callers establish actor access and resolve references within the household.
    The journal retains original events, including corrected events.
    All event writes use this interface.
    """

    def __init__(self, client: DocumentClient, household_id: str) -> None:
        """Initialise a household's event journal.

        Args:
            client: The document client.
            household_id: The household whose events can be accessed.

        """
        self._client = client
        self._household_id = household_id

    def _read(self, document: Document) -> Event:
        if document.data.get("household_id") != self._household_id:
            log.warning("Event outside household scope", operation="read")
            raise DocumentNotFoundError(document.document_id)
        try:
            return EVENT_MAPPER.from_document(document)
        except DocumentMappingError:
            log.error("Stored event invalid")
            raise

    def append(self, event: Event) -> Event:
        """Record an event or return an identical event already recorded.

        Each write attempts creation with an unused identifier.
        Corrections have their own identifiers and link to earlier events.
        Links can refer to events that arrive later.
        Retry an uncertain write with the same event identifier and fields.

        Args:
            event: The event to record, with its original creation timestamp.

        Returns:
            The persisted event.

        Raises:
            ValueError: If the event belongs to another household.
            DocumentNotFoundError: If the household is absent.
            DocumentConflictError: If the identifier has different content.
            DocumentMappingError: If the event or stored document is invalid.
            DocumentTransportError: If communication with the provider fails.

        """
        if event.household_id != self._household_id:
            log.warning("Event outside household scope", operation="append")
            raise ValueError("The event belongs to another household")
        document = EVENT_MAPPER.to_document(event)
        HouseholdStore(self._client).get(self._household_id)
        try:
            stored = self._client.put(document)
        except DocumentConflictError as conflict:
            try:
                existing = self.get(event.event_id)
            except DocumentNotFoundError as error:
                log.warning("Event write conflict")
                raise conflict from error
            if existing != EVENT_MAPPER.from_document(document):
                log.warning("Event write conflict")
                raise
            log.debug("Event already recorded")
            return existing
        return self._read(stored)

    def get(self, event_id: str) -> Event:
        """Retrieve an event by identifier.

        Args:
            event_id: The event identifier.

        Returns:
            The recorded event.

        Raises:
            DocumentNotFoundError: If the event is absent or belongs
                to another household.
            DocumentMappingError: If the stored event is invalid.
            DocumentTransportError: If communication with the provider fails.

        """
        return self._read(self._client.get(event_id))

    def list(
        self,
        *,
        since: datetime,
        before: datetime,
        subject_id: str | None = None,
        event_type: EventType | None = None,
        event_pressure: EventPressure | None = None,
    ) -> builtins.list[Event]:
        """Retrieve events in effective time order.

        Effective time is the occurrence timestamp when present,
        otherwise the creation timestamp.
        Events with equal effective times are ordered by identifier.
        The client applies the time bounds and all supplied filters.
        The journal hydrates and orders only matching events.

        Args:
            since: Inclusive lower time bound, with timezone.
            before: Exclusive upper time bound, with timezone.
            subject_id: Restrict results to this subject, if supplied.
            event_type: Restrict results to this event type, if supplied.
            event_pressure: Restrict results to this pressure, if supplied.

        Returns:
            Matching events in ascending effective time order.

        Raises:
            ValueError: If a time bound is naive or the range is reversed.
            DocumentNotFoundError: If a result belongs to another household.
            DocumentMappingError: If a stored event is invalid.
            DocumentTransportError: If communication with the provider fails.

        """
        interval = TimestampRange("effective_at", since, before)
        match = {"type": "event", "household_id": self._household_id}
        if subject_id is not None:
            match["subject_id"] = subject_id
        if event_type is not None:
            match["event_type"] = event_type.value
        if event_pressure is not None:
            match["event_pressure"] = event_pressure.value

        events = [
            self._read(doc)
            for doc in self._client.query(match, interval=interval)
        ]
        return sorted(
            events, key=lambda event: (event.effective, event.event_id)
        )
