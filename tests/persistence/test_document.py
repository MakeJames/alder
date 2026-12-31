"""Test the provider-independent document representation and error types."""

from dataclasses import FrozenInstanceError, replace

import pytest

from alder.persistence.document import Document
from alder.persistence.errors import (
    DocumentClientError,
    DocumentConflictError,
    DocumentNotFoundError,
    DocumentTransportError,
)


def test_new_document() -> None:
    """R-BICEP: Right."""
    document = Document("activity-1", {"name": "Reset kitchen"})
    assert document.document_id == "activity-1"
    assert document.data == {"name": "Reset kitchen"}
    assert document.revision is None
    with pytest.raises(FrozenInstanceError):
        document.document_id = "activity-2"  # type: ignore[misc]


@pytest.mark.parametrize(
    ("document_id", "revision", "message"),
    [
        ("", None, "identifier cannot be empty"),
        ("activity-1", "", "revision cannot be empty"),
    ],
)
def test_empty_metadata(
    document_id: str, revision: str | None, message: str
) -> None:
    """R-BICEP: Boundary."""
    with pytest.raises(ValueError, match=message):
        Document(document_id, {}, revision)


def test_replace_document() -> None:
    """R-BICEP: Right."""
    original = Document("activity-1", {"name": "Kitchen"}, "opaque")
    updated = replace(original, data={"name": "Hall"})
    assert updated.document_id == original.document_id
    assert updated.revision == original.revision
    assert original.data == {"name": "Kitchen"}


@pytest.mark.parametrize(
    "error_type", [DocumentNotFoundError, DocumentConflictError]
)
def test_document_error_identity(
    error_type: type[DocumentNotFoundError] | type[DocumentConflictError],
) -> None:
    """R-BICEP: Right."""
    error = error_type("event-1")
    assert isinstance(error, DocumentClientError)
    assert error.document_id == "event-1"
    assert "event-1" in str(error)


def test_transport_error() -> None:
    """R-BICEP: Right."""
    error = DocumentTransportError("Document store unavailable")
    assert isinstance(error, DocumentClientError)
    assert not isinstance(error, DocumentNotFoundError)
