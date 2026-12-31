"""Define the injectable document client contract."""

from collections.abc import Mapping, Sequence
from typing import Protocol

from alder.persistence.document import Document


class DocumentClient(Protocol):
    """A synchronous, provider-independent document client.

    Implementations operate within a single document store.
    All returned document payloads are independent snapshots.
    Clients translate provider failures into DocumentClientError subclasses,
    not absent records or successful responses.
    """

    def check(self, document_id: str) -> bool:
        """Return whether the document currently exists.

        A missing document returns False.
        Other failures raise DocumentTransportError.
        This check does not reserve the document or its revision.
        """
        ...

    def get(self, document_id: str) -> Document:
        """Retrieve a document with its current revision.

        Raise DocumentNotFoundError if the document is absent.
        """
        ...

    def fetch(self, document_ids: Sequence[str]) -> list[Document]:
        """Retrieve documents in the requested order, retaining repetitions.

        An empty sequence returns an empty list.
        If any document is missing, raise DocumentNotFoundError for
        the first missing identifier in request order; return no partial list.
        """
        ...

    def query(self, match: Mapping[str, str]) -> list[Document]:
        """Find documents matching all supplied top-level string fields.

        Match string values exactly and case-sensitively.
        Missing, nested or non-string fields do not match.
        Require at least one field; reject empty field names, dotted paths
        and names beginning with '$' with ValueError.
        Return all matches in unspecified order, or an empty list.
        No provider-specific selectors or query operators are supported.
        """
        ...

    def put(self, document: Document) -> Document:
        """Create or replace a document and return its new revision.

        A document with no revision may only be created.
        A supplied revision must match the currently stored revision.
        Both preconditions are atomic; raise DocumentConflictError otherwise.
        Replace the entire payload, rather than merging fields.
        Do not mutate the supplied document.
        """
        ...
