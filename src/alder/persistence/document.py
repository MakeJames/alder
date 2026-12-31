"""Document representation and validation."""

from dataclasses import dataclass

from pydantic import FiniteFloat, TypeAdapter

type JsonValue = (
    str
    | int
    | FiniteFloat
    | bool
    | None
    | list[JsonValue]
    | dict[str, JsonValue]
)
type JsonObject = dict[str, JsonValue]


@dataclass(frozen=True, slots=True)
class Document:
    """A document and its persistence metadata.

    Attributes:
        document_id: The stable document identifier.
        data: The application payload as a mutable JSON object.
        revision: The opaque revision supplied by the client.
            None for a new document.

    Raises:
        ValueError: If the identifier or a supplied revision is empty.

    """

    document_id: str
    data: JsonObject
    revision: str | None = None

    def __post_init__(self) -> None:
        """Validate the document identifier and revision.

        Raises:
            ValueError: If the identifier or a supplied revision is empty.

        """
        if not self.document_id:
            raise ValueError("Document identifier cannot be empty")
        if self.revision == "":
            raise ValueError("Document revision cannot be empty")


DOCUMENT_ADAPTER: TypeAdapter[Document] = TypeAdapter(Document)
