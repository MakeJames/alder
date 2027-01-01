"""Domain stores backed by an injected document client."""

from collections.abc import Sequence
from dataclasses import dataclass

import structlog
from pydantic import BaseModel

from alder.domain.activity import Activity
from alder.domain.household import Household, Space
from alder.domain.membership import Member
from alder.persistence.client import DocumentClient
from alder.persistence.document import Document
from alder.persistence.errors import (
    DocumentConflictError,
    DocumentNotFoundError,
)
from alder.persistence.mapping import (
    ACTIVITY_MAPPER,
    HOUSEHOLD_MAPPER,
    MEMBER_MAPPER,
    SPACE_MAPPER,
    DocumentMapper,
    DocumentMappingError,
)

log = structlog.get_logger(__name__)


@dataclass(frozen=True, slots=True)
class Stored[ModelT: BaseModel]:
    """A domain model retrieved from storage.

    Attributes:
        model: The domain object.
        revision: Its current opaque revision.

    """

    model: ModelT
    revision: str


class _ModelStore[ModelT: BaseModel]:
    """Read and write one kind of independently addressable domain model."""

    def __init__(
        self, client: DocumentClient, mapper: DocumentMapper[ModelT]
    ) -> None:
        self._client = client
        self._mapper = mapper

    def _read(self, document: Document) -> Stored[ModelT]:
        try:
            model = self._mapper.from_document(document)
            if document.revision is None:
                raise DocumentMappingError(
                    document.document_id, "missing revision"
                )
        except DocumentMappingError:
            log.error(
                "Stored document invalid",
                document_type=self._mapper.document_type,
            )
            raise
        return Stored(model, document.revision)

    def _write(self, document: Document) -> Stored[ModelT]:
        try:
            stored = self._client.put(document)
        except DocumentConflictError:
            log.warning(
                "Document write conflict",
                document_type=self._mapper.document_type,
            )
            raise
        return self._read(stored)

    def get(self, document_id: str) -> Stored[ModelT]:
        """Retrieve a domain object by identifier.

        Args:
            document_id: The model identifier.

        Returns:
            The domain object and its current revision.

        Raises:
            DocumentNotFoundError: If the document is absent
                or outside the store's household.
            DocumentMappingError: If the stored document is invalid.
            DocumentTransportError: If communication with the provider fails.

        """
        return self._read(self._client.get(document_id))

    def fetch(self, document_ids: Sequence[str]) -> list[Stored[ModelT]]:
        """Retrieve domain objects in request order.

        Args:
            document_ids: The requested model identifiers.

        Returns:
            Domain objects and revisions, including repeated identifiers.

        Raises:
            DocumentNotFoundError: If a requested document is absent
                or outside the store's household.
            DocumentMappingError: If a retrieved document is invalid.
            DocumentTransportError: If communication with the provider fails.

        """
        return [self._read(doc) for doc in self._client.fetch(document_ids)]

    def put(self, model: ModelT, revision: str | None = None) -> Stored[ModelT]:
        """Create or replace a domain object.

        Args:
            model: The object to persist.
            revision: The current revision for replacement, or None to create.

        Returns:
            The stored domain object with its new revision.

        Raises:
            DocumentConflictError: If the write precondition fails.
            DocumentMappingError: If the model cannot be mapped.
            DocumentTransportError: If communication with the provider fails.

        """
        return self._write(self._mapper.to_document(model, revision))


class HouseholdStore(_ModelStore[Household]):
    """Store households by their stable identifiers."""

    def __init__(self, client: DocumentClient) -> None:
        """Initialise the store.

        Args:
            client: The document client.

        """
        super().__init__(client, HOUSEHOLD_MAPPER)


class MemberStore(_ModelStore[Member]):
    """Store members independently of their household memberships."""

    def __init__(self, client: DocumentClient) -> None:
        """Initialise the store.

        Args:
            client: The document client.

        """
        super().__init__(client, MEMBER_MAPPER)


class _HouseholdScopedStore[ModelT: Space | Activity](_ModelStore[ModelT]):
    """Store records belonging to one household."""

    def __init__(
        self,
        client: DocumentClient,
        mapper: DocumentMapper[ModelT],
        household_id: str,
    ) -> None:
        super().__init__(client, mapper)
        self._household_id = household_id

    def _check_scope(self, document: Document) -> None:
        if document.data.get("household_id") != self._household_id:
            log.warning(
                "Document outside household scope",
                document_type=self._mapper.document_type,
                operation="read",
            )
            raise DocumentNotFoundError(document.document_id)

    def _read(self, document: Document) -> Stored[ModelT]:
        self._check_scope(document)
        return super()._read(document)

    def _check_references(self, model: ModelT) -> None:
        HouseholdStore(self._client).get(model.household_id)

    def put(self, model: ModelT, revision: str | None = None) -> Stored[ModelT]:
        """Create or replace an object belonging to this household.

        Args:
            model: The domain object.
            revision: The current revision for replacement, or None to create.

        Returns:
            The stored object with its new revision.

        Raises:
            ValueError: If the object belongs to another household.
            DocumentNotFoundError: If a referenced object is absent
                or an object belongs to another household.
            DocumentConflictError: If the write precondition fails.
            DocumentMappingError: If a document cannot be mapped.
            DocumentTransportError: If communication with the provider fails.

        """
        if model.household_id != self._household_id:
            log.warning(
                "Document outside household scope",
                document_type=self._mapper.document_type,
                operation="put",
            )
            raise ValueError("The model belongs to another household")
        document = self._mapper.to_document(model, revision)
        if revision is not None:
            try:
                current = self._client.get(document.document_id)
            except DocumentNotFoundError as error:
                log.warning(
                    "Document write conflict",
                    document_type=self._mapper.document_type,
                )
                raise DocumentConflictError(document.document_id) from error
            self._read(current)
        self._check_references(model)
        return self._write(document)

    def list(self) -> list[Stored[ModelT]]:
        """Retrieve this household's objects of the store's type.

        Returns:
            Domain objects and revisions in unspecified order.

        Raises:
            DocumentMappingError: If a retrieved document is invalid.
            DocumentNotFoundError: If a result belongs to another household.
            DocumentTransportError: If communication with the provider fails.

        """
        documents = self._client.query(
            {
                "type": self._mapper.document_type,
                "household_id": self._household_id,
            }
        )
        return [self._read(document) for document in documents]


class SpaceStore(_HouseholdScopedStore[Space]):
    """Store the independently addressable spaces of one household."""

    def __init__(self, client: DocumentClient, household_id: str) -> None:
        """Initialise a household's space store.

        Args:
            client: The document client.
            household_id: The household whose spaces can be accessed.

        """
        super().__init__(client, SPACE_MAPPER, household_id)


class ActivityStore(_HouseholdScopedStore[Activity]):
    """Store the independently addressable activities of one household."""

    def __init__(self, client: DocumentClient, household_id: str) -> None:
        """Initialise a household's activity store.

        Args:
            client: The document client.
            household_id: The household whose activities can be accessed.

        """
        super().__init__(client, ACTIVITY_MAPPER, household_id)

    def _check_references(self, model: Activity) -> None:
        super()._check_references(model)
        SpaceStore(self._client, self._household_id).fetch(model.space_ids)
