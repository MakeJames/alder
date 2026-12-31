"""Represent independently addressable JSON documents."""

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

    The document identifier is stable and independent of the provider.
    The revision is an opaque token, not part of the domain payload.
    A new document has no revision.

    The payload is mutable JSON data.
    Clients must isolate it from their internal state on reads and writes.
    """

    document_id: str
    data: JsonObject
    revision: str | None = None

    def __post_init__(self) -> None:
        """Require non-empty identifiers and supplied revision tokens."""
        if not self.document_id:
            raise ValueError("Document identifier cannot be empty")
        if self.revision == "":
            raise ValueError("Document revision cannot be empty")


DOCUMENT_ADAPTER: TypeAdapter[Document] = TypeAdapter(Document)
