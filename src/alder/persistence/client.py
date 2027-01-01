"""Document client interface."""

from collections.abc import Mapping, Sequence
from typing import Protocol

from alder.persistence.document import Document
from alder.persistence.query import TimestampRange


class DocumentClient(Protocol):
    """A synchronous interface to a document store.

    Clients return independent copies of document payloads
    and translate provider failures into DocumentClientError subclasses.

    Clients log operations, outcomes, counts and durations using structlog.
    Ordinary reads, misses and revision conflicts use DEBUG;
    successful writes and client initialisation use INFO.
    Provider failures use ERROR.
    Stores and journals log scope violations and unreconciled conflicts
    at WARNING, and invalid stored documents at ERROR.

    Log operational metadata only.
    Keep document identifiers, payloads, revisions, query fields and values,
    credentials and raw exception details out of logs.
    Time network requests within the provider implementation.
    """

    def check(self, document_id: str) -> bool:
        """Check whether a document exists.

        Writes check their own revision preconditions.

        Args:
            document_id: The document identifier.

        Returns:
            True if the document exists, False if absent.

        Raises:
            DocumentTransportError: If communication with the provider fails.

        """
        ...

    def get(self, document_id: str) -> Document:
        """Retrieve a document by its identifier.

        Args:
            document_id: The document identifier.

        Returns:
            The document with its current revision.

        Raises:
            DocumentNotFoundError: If the document is absent.
            DocumentTransportError: If retrieval fails at the provider.

        """
        ...

    def fetch(self, document_ids: Sequence[str]) -> list[Document]:
        """Retrieve a sequence of documents.

        Args:
            document_ids: The document identifiers in retrieval order.

        Returns:
            All requested documents with their current revisions,
            in input order, including repeated identifiers.
            An empty request returns an empty list.

        Raises:
            DocumentNotFoundError: For the first absent identifier
                in request order.
            DocumentTransportError: If retrieval fails at the provider.

        """
        ...

    def query(
        self,
        match: Mapping[str, str],
        *,
        interval: TimestampRange | None = None,
    ) -> list[Document]:
        """Find documents by matching top-level string fields.

        Each supplied field must equal the specified string.
        Matching is case-sensitive.
        If an interval is supplied, the provider matches only documents
        whose specified timestamp field falls within that interval.
        Timestamp fields use the fixed-precision UTC timestamp key.

        Args:
            match: One or more plain, top-level field names
                and their expected string values.
            interval: Optional half-open range over a sortable UTC timestamp
                field. Missing and non-string timestamp values do not match.

        Returns:
            A list of matching documents with their current revisions
            in unspecified order.
            An empty list if no documents match.

        Raises:
            ValueError: If the query is empty or contains an empty field
                name, a dotted path or a field name beginning with '$'.
            DocumentTransportError: If the query fails at the provider.

        """
        ...

    def put(self, document: Document) -> Document:
        """Create or replace a document.

        The provider checks the write preconditions
        and writes the document atomically.
        Creation requires an absent revision and an unused identifier.
        Replacing a document requires its current revision
        and writes the entire payload.

        Args:
            document: The document to store.

        Returns:
            The stored document with its new revision.
            The supplied document remains unchanged.

        Raises:
            DocumentConflictError: If the identifier already exists on
                creation, or if the document is absent or the revision
                differs on replacement.
            DocumentTransportError: If communication fails during the write.
                The outcome of the write may be unknown.

        """
        ...
