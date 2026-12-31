"""Reusable behavioural contract for every document client.

An implementation inherits DocumentClientContract in a test_*.py module
and supplies a function-scoped client fixture with an empty document store.
"""

from dataclasses import replace

import pytest

from alder.persistence.client import DocumentClient
from alder.persistence.document import Document
from alder.persistence.errors import (
    DocumentConflictError,
    DocumentNotFoundError,
)


class DocumentClientContract:
    """Provider-independent requirements for a document client."""

    def test_missing_document(self, client: DocumentClient) -> None:
        """Distinguish a missing document from a successful retrieval."""
        assert client.check("activity-missing") is False
        with pytest.raises(DocumentNotFoundError) as error:
            client.get("activity-missing")
        assert error.value.document_id == "activity-missing"

    def test_create_and_retrieve(self, client: DocumentClient) -> None:
        """Create, check and read a document with a generated revision."""
        incoming = Document("activity-1", {"name": "Reset kitchen"})
        created = client.put(incoming)
        assert client.check(incoming.document_id) is True
        assert incoming.revision is None
        assert created.document_id == incoming.document_id
        assert created.data == incoming.data
        assert isinstance(created.revision, str)
        assert created.revision
        assert client.get(incoming.document_id) == created

    def test_duplicate_creation(self, client: DocumentClient) -> None:
        """A create must not silently overwrite an existing document."""
        incoming = Document("activity-1", {"name": "Kitchen"})
        created = client.put(incoming)
        with pytest.raises(DocumentConflictError) as error:
            client.put(incoming)
        assert error.value.document_id == incoming.document_id
        assert client.get(incoming.document_id) == created

    def test_replace_with_revision(self, client: DocumentClient) -> None:
        """A matching revision permits full replacement, not a merge."""
        original = client.put(
            Document("activity-1", {"name": "Kitchen", "active": True})
        )
        incoming = replace(original, data={"name": "Hall"})
        updated = client.put(incoming)
        assert updated.document_id == original.document_id
        assert updated.data == {"name": "Hall"}
        assert isinstance(updated.revision, str)
        assert updated.revision
        assert updated.revision != original.revision
        assert incoming.revision == original.revision
        assert client.get(original.document_id) == updated

    def test_stale_revision(self, client: DocumentClient) -> None:
        """A stale writer cannot overwrite a more recent successful write."""
        original = client.put(Document("activity-1", {"name": "Kitchen"}))
        other_reader = client.get(original.document_id)
        updated = client.put(replace(original, data={"name": "Hall"}))
        with pytest.raises(DocumentConflictError) as error:
            client.put(replace(other_reader, data={"name": "Bedroom"}))
        assert error.value.document_id == original.document_id
        assert client.get(original.document_id) == updated

    def test_update_of_missing_document(self, client: DocumentClient) -> None:
        """Supplying a revision never implicitly creates a new document."""
        with pytest.raises(DocumentConflictError) as error:
            client.put(Document("activity-missing", {}, "opaque"))
        assert error.value.document_id == "activity-missing"
        assert client.check("activity-missing") is False

    def test_fetch_empty(self, client: DocumentClient) -> None:
        """An empty batch requires no documents."""
        assert client.fetch([]) == []

    def test_fetch_order_and_repetitions(self, client: DocumentClient) -> None:
        """Retrieve documents in requested order with repeated identifiers."""
        first = client.put(Document("activity-1", {"name": "Kitchen"}))
        second = client.put(Document("activity-2", {"name": "Hall"}))
        assert client.fetch(
            [second.document_id, first.document_id, second.document_id]
        ) == [second, first, second]

    def test_fetch_missing(self, client: DocumentClient) -> None:
        """An incomplete batch fails with the first missing identifier."""
        client.put(Document("activity-1", {}))
        with pytest.raises(DocumentNotFoundError) as error:
            client.fetch(["activity-1", "absent-1", "absent-2"])
        assert error.value.document_id == "absent-1"

    def test_query_exact_match(self, client: DocumentClient) -> None:
        """Queries match all supplied top-level string fields exactly."""
        matching = [
            client.put(
                Document(
                    f"activity-{key}",
                    {"household_id": "house-a", "type": "activity"},
                )
            )
            for key in ["1", "2"]
        ]
        for key, data in [
            ("wrong-type", {"household_id": "house-a", "type": "event"}),
            ("wrong-house", {"household_id": "house-b", "type": "activity"}),
            ("wrong-case", {"household_id": "House-A", "type": "activity"}),
            ("missing", {"type": "activity"}),
            ("array", {"household_id": ["house-a"], "type": "activity"}),
            (
                "nested",
                {"household_id": {"value": "house-a"}, "type": "activity"},
            ),
        ]:
            client.put(Document(f"document-{key}", data))
        result = client.query({"household_id": "house-a", "type": "activity"})
        assert sorted(result, key=lambda doc: doc.document_id) == matching

    def test_query_empty_result(self, client: DocumentClient) -> None:
        """A valid query with no matches returns an empty list."""
        assert client.query({"type": "activity"}) == []

    @pytest.mark.parametrize(
        "match",
        [{}, {"": "activity"}, {"$or": "activity"}, {"a.b": "activity"}],
    )
    def test_invalid_query(
        self, client: DocumentClient, match: dict[str, str]
    ) -> None:
        """Do not accept empty queries or provider-specific operators."""
        with pytest.raises(ValueError, match=r".+"):
            client.query(match)

    def test_write_isolation(self, client: DocumentClient) -> None:
        """Mutating submitted or returned payloads cannot change stored data."""
        incoming = Document("activity-1", {"items": ["original"]})
        stored = client.put(incoming)
        incoming_items = incoming.data["items"]
        stored_items = stored.data["items"]
        assert isinstance(incoming_items, list)
        assert isinstance(stored_items, list)
        incoming_items.append("changed")
        stored_items.append("also changed")
        assert client.get(incoming.document_id).data == {"items": ["original"]}

    @pytest.mark.parametrize("read", ["get", "fetch", "query"])
    def test_read_isolation(self, client: DocumentClient, read: str) -> None:
        """Returned nested payloads are not storage references."""
        original = client.put(
            Document("activity-1", {"type": "activity", "items": ["original"]})
        )
        if read == "get":
            document = client.get(original.document_id)
        elif read == "fetch":
            document = client.fetch([original.document_id])[0]
        else:
            document = client.query({"type": "activity"})[0]
        items = document.data["items"]
        assert isinstance(items, list)
        items.append("caller change")
        assert client.get(original.document_id).data == {
            "type": "activity",
            "items": ["original"],
        }

    def test_repeated_fetch_isolation(self, client: DocumentClient) -> None:
        """Repeated IDs return independent snapshots, not aliases."""
        stored = client.put(Document("activity-1", {"items": ["original"]}))
        first, second = client.fetch([stored.document_id, stored.document_id])
        first_items = first.data["items"]
        assert isinstance(first_items, list)
        first_items.append("changed")
        assert second.data == {"items": ["original"]}
        assert client.get(stored.document_id).data == {"items": ["original"]}

    def test_query_reflects_replacement(self, client: DocumentClient) -> None:
        """A result reflects the most recent successful replacement."""
        created = client.put(
            Document(
                "activity-1", {"type": "activity", "household_id": "house-a"}
            )
        )
        updated = client.put(
            replace(
                created, data={"type": "activity", "household_id": "house-b"}
            )
        )
        assert client.query({"household_id": "house-a"}) == []
        assert client.query({"household_id": "house-b"}) == [updated]
