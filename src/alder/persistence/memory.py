"""In-memory document persistence."""

from collections.abc import Iterable, Mapping, Sequence
from copy import deepcopy
from dataclasses import replace
from threading import Lock
from uuid import uuid4

from alder.persistence.client import DocumentClient
from alder.persistence.document import Document
from alder.persistence.errors import (
    DocumentConflictError,
    DocumentNotFoundError,
)
from alder.persistence.query import TimestampRange, timestamp_key


class InMemoryDocumentClient(DocumentClient):
    """Store documents in a dictionary keyed by identifier.

    Each instance owns its store.
    Documents live for the lifetime of the instance.
    A lock serialises access to the store.
    """

    def __init__(self, documents: Iterable[Document] = ()) -> None:
        """Initialise a document store with optional seed documents.

        Args:
            documents: New documents with unique identifiers and no revision.

        Raises:
            DocumentConflictError: If a seed identifier is repeated
                or a seed document supplies a revision.

        """
        self._documents: dict[str, Document] = {}
        self._lock = Lock()
        for document in documents:
            self.put(document)

    def check(self, document_id: str) -> bool:
        """Check whether a document exists.

        Args:
            document_id: The document identifier.

        Returns:
            True if the document exists, False if absent.

        """
        with self._lock:
            return document_id in self._documents

    def get(self, document_id: str) -> Document:
        """Retrieve a document by identifier.

        Args:
            document_id: The document identifier.

        Returns:
            An independent copy of the document with its current revision.

        Raises:
            DocumentNotFoundError: If the document is absent.

        """
        with self._lock:
            try:
                return deepcopy(self._documents[document_id])
            except KeyError as error:
                raise DocumentNotFoundError(document_id) from error

    def fetch(self, document_ids: Sequence[str]) -> list[Document]:
        """Retrieve documents in request order.

        Args:
            document_ids: Document identifiers, including repetitions.

        Returns:
            Independent copies of all requested documents.

        Raises:
            DocumentNotFoundError: For the first absent identifier.

        """
        return [self.get(document_id) for document_id in document_ids]

    def query(
        self,
        match: Mapping[str, str],
        *,
        interval: TimestampRange | None = None,
    ) -> list[Document]:
        """Find documents matching all supplied top-level fields.

        Args:
            match: Field names and their expected string values.
            interval: Optional half-open range over a sortable UTC timestamp.

        Returns:
            Independent copies of matching documents in unspecified order.

        Raises:
            ValueError: If the query is empty or contains an empty field,
                dotted path or field beginning with '$'.

        """
        if not match or any(
            not key or "." in key or key.startswith("$") for key in match
        ):
            raise ValueError("Expected one or more plain top-level fields")

        lower = timestamp_key(interval.since) if interval is not None else ""
        upper = timestamp_key(interval.before) if interval is not None else ""
        with self._lock:
            return [
                deepcopy(document)
                for document in self._documents.values()
                if all(
                    document.data.get(key) == value
                    for key, value in match.items()
                )
                and (
                    interval is None
                    or (
                        isinstance(
                            value := document.data.get(interval.field), str
                        )
                        and lower <= value < upper
                    )
                )
            ]

    def put(self, document: Document) -> Document:
        """Create or replace a document atomically.

        Args:
            document: The document to store.
                Supply its current revision when replacing a document.

        Returns:
            An independent copy of the stored document with a new revision.

        Raises:
            DocumentConflictError: If creating a duplicate document,
                or replacing an absent document or a stale revision.

        """
        with self._lock:
            current = self._documents.get(document.document_id)
            if current is None:
                if document.revision is not None:
                    raise DocumentConflictError(document.document_id)
            elif document.revision != current.revision:
                raise DocumentConflictError(document.document_id)

            stored = replace(
                document, data=deepcopy(document.data), revision=uuid4().hex
            )
            self._documents[document.document_id] = stored
            return deepcopy(stored)
