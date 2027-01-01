"""Append-only storage for household events."""

from datetime import datetime

from alder.domain.event import Event
from alder.persistence.client import DocumentClient
from alder.persistence.document import Document
from alder.persistence.errors import (
    DocumentConflictError,
    DocumentNotFoundError,
)
from alder.persistence.mapping import EVENT_MAPPER
from alder.persistence.stores import HouseholdStore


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
            raise DocumentNotFoundError(document.document_id)
        return EVENT_MAPPER.from_document(document)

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
            raise ValueError("The event belongs to another household")
        document = EVENT_MAPPER.to_document(event)
        HouseholdStore(self._client).get(self._household_id)
        try:
            stored = self._client.put(document)
        except DocumentConflictError as conflict:
            try:
                existing = self.get(event.event_id)
            except DocumentNotFoundError as error:
                raise conflict from error
            if existing != EVENT_MAPPER.from_document(document):
                raise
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
        subject_id: str | None = None,
        since: datetime | None = None,
        before: datetime | None = None,
    ) -> list[Event]:
        """Retrieve events in effective time order.

        Effective time is the occurrence timestamp when present,
        otherwise the creation timestamp.
        Events with equal effective times are ordered by identifier.
        The client filters by household and subject;
        the journal applies time bounds and ordering.

        Args:
            subject_id: Restrict results to this subject, if supplied.
            since: Inclusive lower time bound, with timezone.
            before: Exclusive upper time bound, with timezone.

        Returns:
            Matching events in ascending effective time order.

        Raises:
            ValueError: If a time bound is naive or the range is reversed.
            DocumentNotFoundError: If a result belongs to another household.
            DocumentMappingError: If a stored event is invalid.
            DocumentTransportError: If communication with the provider fails.

        """
        if any(
            bound is not None and bound.utcoffset() is None
            for bound in (since, before)
        ):
            raise ValueError("Time bounds must include a timezone")
        if since is not None and before is not None and since > before:
            raise ValueError("Time range is reversed")

        match = {"type": "event", "household_id": self._household_id}
        if subject_id is not None:
            match["subject_id"] = subject_id

        events = [self._read(doc) for doc in self._client.query(match)]
        return sorted(
            (
                event
                for event in events
                if (since is None or event.effective >= since)
                and (before is None or event.effective < before)
            ),
            key=lambda event: (event.effective, event.event_id),
        )
