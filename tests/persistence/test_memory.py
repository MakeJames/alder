"""Test the in-memory document client."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Barrier

import pytest

from alder.persistence.client import DocumentClient
from alder.persistence.document import Document
from alder.persistence.errors import DocumentConflictError
from alder.persistence.memory import InMemoryDocumentClient
from tests.persistence.contract import DocumentClientContract


class TestInMemoryDocumentClient(DocumentClientContract):
    """Run the shared contract against an empty memory store."""

    @pytest.fixture
    def client(self) -> DocumentClient:
        """Return a fresh in-memory client."""
        return InMemoryDocumentClient()


def test_instances_are_isolated() -> None:
    """R-BICEP: Right."""
    first = InMemoryDocumentClient()
    second = InMemoryDocumentClient()
    first.put(Document("activity-1", {"name": "Kitchen"}))
    assert second.check("activity-1") is False
    second.put(Document("activity-1", {"name": "Hall"}))
    assert first.get("activity-1").data == {"name": "Kitchen"}
    assert second.get("activity-1").data == {"name": "Hall"}


def test_replacement_isolation() -> None:
    """R-BICEP: Right."""
    client = InMemoryDocumentClient()
    created = client.put(Document("activity-1", {}))
    incoming = replace(created, data={"details": {"items": ["original"]}})
    updated = client.put(incoming)
    incoming_details = incoming.data["details"]
    updated_details = updated.data["details"]
    assert isinstance(incoming_details, dict)
    assert isinstance(updated_details, dict)
    incoming_items = incoming_details["items"]
    updated_items = updated_details["items"]
    assert isinstance(incoming_items, list)
    assert isinstance(updated_items, list)
    incoming_items.append("input change")
    updated_items.append("output change")
    assert client.get(created.document_id).data == {
        "details": {"items": ["original"]},
    }


def _concurrent_writes(
    client: DocumentClient, first: Document, second: Document
) -> list[Document | None]:
    """Attempt two writes from separate threads."""
    barrier = Barrier(2, timeout=5)

    def write(document: Document) -> Document | None:
        barrier.wait()
        try:
            return client.put(document)
        except DocumentConflictError:
            return None

    with ThreadPoolExecutor(max_workers=2) as executor:
        return list(executor.map(write, [first, second]))


def test_concurrent_creation() -> None:
    """R-BICEP: Error."""
    client = InMemoryDocumentClient()
    results = _concurrent_writes(
        client,
        Document("activity-1", {"name": "Kitchen"}),
        Document("activity-1", {"name": "Hall"}),
    )
    assert results.count(None) == 1
    assert client.get("activity-1") in results


def test_concurrent_replacement() -> None:
    """R-BICEP: Error."""
    client = InMemoryDocumentClient()
    original = client.put(Document("activity-1", {"name": "Kitchen"}))
    results = _concurrent_writes(
        client,
        replace(original, data={"name": "Hall"}),
        replace(original, data={"name": "Bedroom"}),
    )
    assert results.count(None) == 1
    stored = client.get(original.document_id)
    assert stored in results
    assert stored.revision != original.revision


def test_seed_documents() -> None:
    """R-BICEP: Right."""
    documents = [
        Document("activity-1", {"name": "Kitchen"}),
        Document("activity-2", {"name": "Hall"}),
    ]
    client = InMemoryDocumentClient(iter(documents))
    stored = client.fetch([document.document_id for document in documents])
    assert [document.data for document in stored] == [
        document.data for document in documents
    ]
    assert all(document.revision for document in stored)
    assert all(document.revision is None for document in documents)


def test_seed_isolation() -> None:
    """R-BICEP: Right."""
    document = Document("activity-1", {"items": ["original"]})
    first = InMemoryDocumentClient([document])
    second = InMemoryDocumentClient([document])
    items = document.data["items"]
    assert isinstance(items, list)
    items.append("fixture change")
    assert first.get(document.document_id).data == {"items": ["original"]}
    assert second.get(document.document_id).data == {"items": ["original"]}
    first.put(replace(first.get(document.document_id), data={"items": []}))
    assert second.get(document.document_id).data == {"items": ["original"]}


def test_duplicate_seed_identifier() -> None:
    """R-BICEP: Error."""
    with pytest.raises(DocumentConflictError) as error:
        InMemoryDocumentClient([Document("activity-1", {})] * 2)
    assert error.value.document_id == "activity-1"


def test_seed_with_revision() -> None:
    """R-BICEP: Error."""
    with pytest.raises(DocumentConflictError) as error:
        InMemoryDocumentClient([Document("activity-1", {}, "opaque")])
    assert error.value.document_id == "activity-1"
