"""In-memory document persistence."""

from collections.abc import Iterable, Mapping, Sequence
from copy import deepcopy
from dataclasses import replace
from threading import Lock
from time import perf_counter
from uuid import uuid4

import structlog

from alder.persistence.client import DocumentClient
from alder.persistence.document import Document
from alder.persistence.errors import (
    DocumentConflictError,
    DocumentNotFoundError,
)
from alder.persistence.query import TimestampRange, timestamp_key

log = structlog.get_logger(__name__)


def _elapsed_ms(started: float) -> float:
    """Return the elapsed time in milliseconds."""
    return round((perf_counter() - started) * 1000, 3)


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
        started = perf_counter()
        self._documents: dict[str, Document] = {}
        self._lock = Lock()
        try:
            for document in documents:
                self._put(document)
        except DocumentConflictError:
            log.warning(
                "Document client initialisation rejected",
                outcome="conflict",
                duration_ms=_elapsed_ms(started),
            )
            raise
        log.info(
            "Document client initialised",
            document_count=len(self._documents),
            duration_ms=_elapsed_ms(started),
        )

    def check(self, document_id: str) -> bool:
        """Check whether a document exists.

        Args:
            document_id: The document identifier.

        Returns:
            True if the document exists, False if absent.

        """
        started = perf_counter()
        with self._lock:
            found = document_id in self._documents
        log.debug(
            "Document operation",
            operation="check",
            outcome="found" if found else "not_found",
            duration_ms=_elapsed_ms(started),
        )
        return found

    def _get(self, document_id: str) -> Document:
        with self._lock:
            try:
                return deepcopy(self._documents[document_id])
            except KeyError as error:
                raise DocumentNotFoundError(document_id) from error

    def get(self, document_id: str) -> Document:
        """Retrieve a document by identifier.

        Args:
            document_id: The document identifier.

        Returns:
            An independent copy of the document with its current revision.

        Raises:
            DocumentNotFoundError: If the document is absent.

        """
        started = perf_counter()
        try:
            document = self._get(document_id)
        except DocumentNotFoundError:
            log.debug(
                "Document operation",
                operation="get",
                outcome="not_found",
                duration_ms=_elapsed_ms(started),
            )
            raise
        log.debug(
            "Document operation",
            operation="get",
            outcome="found",
            duration_ms=_elapsed_ms(started),
        )
        return document

    def fetch(self, document_ids: Sequence[str]) -> list[Document]:
        """Retrieve documents in request order.

        Args:
            document_ids: Document identifiers, including repetitions.

        Returns:
            Independent copies of all requested documents.

        Raises:
            DocumentNotFoundError: For the first absent identifier.

        """
        started = perf_counter()
        try:
            documents = [self._get(document_id) for document_id in document_ids]
        except DocumentNotFoundError:
            log.debug(
                "Document operation",
                operation="fetch",
                outcome="not_found",
                requested_count=len(document_ids),
                duration_ms=_elapsed_ms(started),
            )
            raise
        log.debug(
            "Document operation",
            operation="fetch",
            outcome="success",
            result_count=len(documents),
            duration_ms=_elapsed_ms(started),
        )
        return documents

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
        started = perf_counter()
        if not match or any(
            not key or "." in key or key.startswith("$") for key in match
        ):
            log.debug(
                "Document operation",
                operation="query",
                outcome="invalid",
                duration_ms=_elapsed_ms(started),
            )
            raise ValueError("Expected one or more plain top-level fields")

        lower = timestamp_key(interval.since) if interval is not None else ""
        upper = timestamp_key(interval.before) if interval is not None else ""
        with self._lock:
            documents = [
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
        log.debug(
            "Document operation",
            operation="query",
            outcome="success",
            result_count=len(documents),
            filter_count=len(match),
            bounded=interval is not None,
            duration_ms=_elapsed_ms(started),
        )
        return documents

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
        started = perf_counter()
        action = "create" if document.revision is None else "replace"
        try:
            stored, document_count = self._put(document)
        except DocumentConflictError:
            # The caller determines whether a conflict is an expected retry.
            log.debug(
                "Document operation",
                operation="put",
                action=action,
                outcome="conflict",
                duration_ms=_elapsed_ms(started),
            )
            raise
        log.info(
            "Document operation",
            operation="put",
            action=action,
            outcome="success",
            document_count=document_count,
            duration_ms=_elapsed_ms(started),
        )
        return stored

    def _put(self, document: Document) -> tuple[Document, int]:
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
            return deepcopy(stored), len(self._documents)
