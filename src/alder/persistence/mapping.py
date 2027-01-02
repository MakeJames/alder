"""Map independently addressable domain objects to documents."""

from dataclasses import dataclass, replace

from pydantic import BaseModel, ValidationError

from alder.domain.activity import Activity
from alder.domain.calendar import CalendarEntry
from alder.domain.event import Event
from alder.domain.household import Household, Space
from alder.domain.identifier import IdentifierNamespace, validate_identifier
from alder.domain.membership import Member, Membership
from alder.persistence.document import DOCUMENT_ADAPTER, Document, JsonObject
from alder.persistence.query import timestamp_key

SCHEMA_VERSION = 1


class DocumentMappingError(ValueError):
    """A document cannot be interpreted by its domain mapper.

    Attributes:
        document_id: The identifier of the affected document.

    """

    def __init__(self, document_id: str, reason: str) -> None:
        """Initialise a mapping failure.

        Args:
            document_id: The affected document identifier.
            reason: The reason mapping failed.

        """
        self.document_id = document_id
        super().__init__(f"Cannot map document {document_id}: {reason}")


@dataclass(frozen=True, slots=True)
class DocumentMapper[ModelT: BaseModel]:
    """Map a domain model to its versioned document representation.

    Attributes:
        model_type: The Pydantic model used to validate domain fields.
        document_type: The document type and identifier namespace.
        id_field: The identifier field in the domain model.

    """

    model_type: type[ModelT]
    document_type: str
    id_field: str

    def _check_identifier(self, document_id: object) -> None:
        if not isinstance(document_id, str):
            raise DocumentMappingError(
                repr(document_id), "expected a string identifier"
            )
        try:
            validate_identifier(
                document_id, IdentifierNamespace(self.document_type)
            )
        except ValueError as error:
            raise DocumentMappingError(
                document_id, f"expected an identifier in {self.document_type}"
            ) from error

    def _serialise(self, model: ModelT) -> JsonObject:
        return model.model_dump(mode="json")

    def to_document(
        self, model: ModelT, revision: str | None = None
    ) -> Document:
        """Serialise a model to a document.

        Args:
            model: The domain object to serialise.
            revision: The current revision when replacing a document.

        Returns:
            A document containing the model's JSON fields and schema metadata.

        Raises:
            DocumentMappingError: If the model cannot be mapped.

        """
        fields = model.model_dump(mode="python", warnings=False)
        document_id = fields.get(self.id_field)
        self._check_identifier(document_id)
        try:
            validated = self.model_type.model_validate(fields, extra="forbid")
        except ValidationError as error:
            raise DocumentMappingError(
                str(document_id), "invalid domain fields"
            ) from error

        fields = self._serialise(validated)
        document_id = str(fields.pop(self.id_field))
        try:
            document = DOCUMENT_ADAPTER.validate_python(
                {
                    "document_id": document_id,
                    "data": {
                        "type": self.document_type,
                        "schema_version": SCHEMA_VERSION,
                        **fields,
                    },
                    "revision": revision,
                },
                extra="forbid",
            )
        except ValidationError as error:
            raise DocumentMappingError(
                document_id, "invalid document envelope"
            ) from error
        # Check the stored representation, including its schema version.
        self.from_document(document)
        return document

    def from_document(self, document: Document) -> ModelT:
        """Reconstruct a domain model from a document.

        Args:
            document: The document to interpret.

        Returns:
            A validated domain object with its identifier restored.

        Raises:
            DocumentMappingError: If the identifier, type, schema version
                or domain fields are invalid.

        """
        self._check_identifier(document.document_id)
        fields = document.data.copy()
        if fields.pop("type", None) != self.document_type:
            raise DocumentMappingError(
                document.document_id, f"expected type {self.document_type}"
            )
        version = fields.pop("schema_version", None)
        if type(version) is not int or version != SCHEMA_VERSION:
            raise DocumentMappingError(
                document.document_id, "unsupported schema version"
            )
        if self.id_field in fields:
            raise DocumentMappingError(
                document.document_id, "identifier must be in the envelope"
            )

        fields[self.id_field] = document.document_id
        try:
            return self.model_type.model_validate(fields, extra="forbid")
        except ValidationError as error:
            raise DocumentMappingError(
                document.document_id, "invalid domain fields"
            ) from error


HOUSEHOLD_MAPPER = DocumentMapper(Household, "household", "household_id")
MEMBER_MAPPER = DocumentMapper(Member, "member", "member_id")
SPACE_MAPPER = DocumentMapper(Space, "space", "space_id")
ACTIVITY_MAPPER = DocumentMapper(Activity, "activity", "activity_id")
MEMBERSHIP_MAPPER = DocumentMapper(Membership, "membership", "membership_id")


class CalendarMapper(DocumentMapper[CalendarEntry]):
    """Map calendar entries with their original creation timestamps."""

    def from_document(self, document: Document) -> CalendarEntry:
        """Reconstruct a calendar entry with its stored creation timestamp.

        Args:
            document: The calendar document.

        Returns:
            The validated calendar entry.

        Raises:
            DocumentMappingError: If the document is invalid or lacks
                its original creation timestamp.

        """
        if "created" not in document.data:
            raise DocumentMappingError(document.document_id, "missing created")
        return super().from_document(document)


CALENDAR_MAPPER = CalendarMapper(CalendarEntry, "calendar", "calendar_id")


class EventMapper(DocumentMapper[Event]):
    """Map an immutable event, including its recorded schema version."""

    def _serialise(self, model: Event) -> JsonObject:
        return {
            **super()._serialise(model),
            "effective_at": timestamp_key(model.effective),
        }

    def from_document(self, document: Document) -> Event:
        """Reconstruct an event with its original creation timestamp.

        Args:
            document: The event document.

        Returns:
            The validated event with its recorded schema version.

        Raises:
            DocumentMappingError: If the stored event is invalid
                or its creation or effective timestamp is invalid.

        """
        if "created" not in document.data:
            raise DocumentMappingError(document.document_id, "missing created")
        fields = document.data.copy()
        effective_at = fields.pop("effective_at", None)
        event = super().from_document(replace(document, data=fields))
        if effective_at != timestamp_key(event.effective):
            raise DocumentMappingError(
                document.document_id, "invalid effective timestamp"
            )
        return event.model_copy(update={"schema_version": SCHEMA_VERSION})


EVENT_MAPPER = EventMapper(Event, "event", "event_id")
