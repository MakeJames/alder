"""Shared tests for document client implementations.

An implementation inherits DocumentClientContract in a test_*.py module
and supplies a function-scoped client fixture with an empty document store.
"""

from collections.abc import Sequence
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from typing import Protocol

import pytest

from alder.persistence.client import DocumentClient
from alder.persistence.document import Document, JsonObject
from alder.persistence.errors import (
    DocumentConflictError,
    DocumentNotFoundError,
)
from alder.persistence.query import TimestampRange, timestamp_key


class DirectOperations(Protocol):
    """Document operations exercised before query support is complete."""

    def check(self, document_id: str) -> bool:
        """Check document existence."""
        ...

    def get(self, document_id: str) -> Document:
        """Retrieve one document."""
        ...

    def fetch(self, document_ids: Sequence[str]) -> list[Document]:
        """Retrieve documents in input order."""
        ...

    def put(self, document: Document) -> Document:
        """Create or replace a document."""
        ...


class DirectOperationsContract:
    """Shared direct document operation cases."""

    def test_missing_document(self, client: DirectOperations) -> None:
        """R-BICEP: Error."""
        assert client.check("activity-missing") is False
        with pytest.raises(DocumentNotFoundError) as error:
            client.get("activity-missing")
        assert error.value.document_id == "activity-missing"

    def test_create_and_retrieve(self, client: DirectOperations) -> None:
        """R-BICEP: Right."""
        incoming = Document("activity-1", {"name": "Reset kitchen"})
        created = client.put(incoming)
        assert client.check(incoming.document_id) is True
        assert incoming.revision is None
        assert created.document_id == incoming.document_id
        assert created.data == incoming.data
        assert isinstance(created.revision, str)
        assert created.revision
        assert client.get(incoming.document_id) == created

    def test_duplicate_creation(self, client: DirectOperations) -> None:
        """R-BICEP: Error."""
        incoming = Document("activity-1", {"name": "Kitchen"})
        created = client.put(incoming)
        with pytest.raises(DocumentConflictError) as error:
            client.put(incoming)
        assert error.value.document_id == incoming.document_id
        assert client.get(incoming.document_id) == created

    def test_replace_with_revision(self, client: DirectOperations) -> None:
        """R-BICEP: Right."""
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

    def test_stale_revision(self, client: DirectOperations) -> None:
        """R-BICEP: Error."""
        original = client.put(Document("activity-1", {"name": "Kitchen"}))
        other_reader = client.get(original.document_id)
        updated = client.put(replace(original, data={"name": "Hall"}))
        with pytest.raises(DocumentConflictError) as error:
            client.put(replace(other_reader, data={"name": "Bedroom"}))
        assert error.value.document_id == original.document_id
        assert client.get(original.document_id) == updated

    def test_update_of_missing_document(self, client: DirectOperations) -> None:
        """R-BICEP: Error."""
        with pytest.raises(DocumentConflictError) as error:
            client.put(Document("activity-missing", {}, "opaque"))
        assert error.value.document_id == "activity-missing"
        assert client.check("activity-missing") is False

    def test_fetch_empty(self, client: DirectOperations) -> None:
        """R-BICEP: Boundary."""
        assert client.fetch([]) == []

    def test_fetch_order_and_repetitions(
        self, client: DirectOperations
    ) -> None:
        """R-BICEP: Boundary."""
        first = client.put(Document("activity-1", {"name": "Kitchen"}))
        second = client.put(Document("activity-2", {"name": "Hall"}))
        assert client.fetch(
            [second.document_id, first.document_id, second.document_id]
        ) == [second, first, second]

    def test_fetch_missing(self, client: DirectOperations) -> None:
        """R-BICEP: Error."""
        client.put(Document("activity-1", {}))
        with pytest.raises(DocumentNotFoundError) as error:
            client.fetch(["activity-1", "absent-1", "absent-2"])
        assert error.value.document_id == "absent-1"

    def test_write_isolation(self, client: DirectOperations) -> None:
        """R-BICEP: Right."""
        incoming = Document("activity-1", {"items": ["original"]})
        stored = client.put(incoming)
        incoming_items = incoming.data["items"]
        stored_items = stored.data["items"]
        assert isinstance(incoming_items, list)
        assert isinstance(stored_items, list)
        incoming_items.append("changed")
        stored_items.append("also changed")
        assert client.get(incoming.document_id).data == {"items": ["original"]}

    def test_get_isolation(self, client: DirectOperations) -> None:
        """R-BICEP: Right."""
        original = client.put(
            Document("activity-1", {"type": "activity", "items": ["original"]})
        )
        document = client.get(original.document_id)
        items = document.data["items"]
        assert isinstance(items, list)
        items.append("caller change")
        assert client.get(original.document_id).data == {
            "type": "activity",
            "items": ["original"],
        }

    def test_fetch_isolation(self, client: DirectOperations) -> None:
        """R-BICEP: Right."""
        original = client.put(
            Document("activity-1", {"type": "activity", "items": ["original"]})
        )
        document = client.fetch([original.document_id])[0]
        items = document.data["items"]
        assert isinstance(items, list)
        items.append("caller change")
        assert client.get(original.document_id).data == {
            "type": "activity",
            "items": ["original"],
        }

    def test_repeated_fetch_isolation(self, client: DirectOperations) -> None:
        """R-BICEP: Boundary."""
        stored = client.put(Document("activity-1", {"items": ["original"]}))
        first, second = client.fetch([stored.document_id, stored.document_id])
        first_items = first.data["items"]
        assert isinstance(first_items, list)
        first_items.append("changed")
        assert second.data == {"items": ["original"]}
        assert client.get(stored.document_id).data == {"items": ["original"]}


class DocumentClientContract(DirectOperationsContract):
    """The complete document client contract, including queries."""

    def test_query_exact_match(self, client: DocumentClient) -> None:
        """R-BICEP: Right."""
        matching = [
            client.put(
                Document(
                    f"activity-{key}",
                    {"household_id": "house-a", "type": "activity"},
                )
            )
            for key in ["1", "2"]
        ]
        non_matching: list[tuple[str, JsonObject]] = [
            ("wrong-type", {"household_id": "house-a", "type": "event"}),
            ("wrong-house", {"household_id": "house-b", "type": "activity"}),
            ("wrong-case", {"household_id": "House-A", "type": "activity"}),
            ("missing", {"type": "activity"}),
            ("array", {"household_id": ["house-a"], "type": "activity"}),
            (
                "nested",
                {"household_id": {"value": "house-a"}, "type": "activity"},
            ),
        ]
        for key, data in non_matching:
            client.put(Document(f"document-{key}", data))
        result = client.query({"household_id": "house-a", "type": "activity"})
        assert sorted(result, key=lambda doc: doc.document_id) == matching

    def test_query_empty_result(self, client: DocumentClient) -> None:
        """R-BICEP: Boundary."""
        assert client.query({"type": "activity"}) == []

    @pytest.mark.parametrize(
        "match",
        [{}, {"": "activity"}, {"$or": "activity"}, {"a.b": "activity"}],
    )
    def test_invalid_query(
        self, client: DocumentClient, match: dict[str, str]
    ) -> None:
        """R-BICEP: Boundary."""
        with pytest.raises(ValueError, match=r".+"):
            client.query(match)

    def test_query_isolation(self, client: DocumentClient) -> None:
        """R-BICEP: Right."""
        original = client.put(
            Document("activity-1", {"type": "activity", "items": ["original"]})
        )
        document = client.query({"type": "activity"})[0]
        items = document.data["items"]
        assert isinstance(items, list)
        items.append("caller change")
        assert client.get(original.document_id).data == {
            "type": "activity",
            "items": ["original"],
        }

    def test_query_reflects_replacement(self, client: DocumentClient) -> None:
        """R-BICEP: Right."""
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

    def test_query_timestamp_range(self, client: DocumentClient) -> None:
        """R-BICEP: Boundary."""
        start = datetime(2027, 1, 1, tzinfo=UTC)
        end = start + timedelta(microseconds=2)
        match: JsonObject = {"type": "sample", "household_id": "house-a"}
        before = timestamp_key(start - timedelta(microseconds=1))
        inside = timestamp_key(start + timedelta(microseconds=1))
        first = client.put(
            Document("sample-1", {**match, "at": timestamp_key(start)})
        )
        second = client.put(Document("sample-2", {**match, "at": inside}))
        non_matching: list[tuple[str, JsonObject]] = [
            ("prior", {**match, "at": before}),
            ("end", {**match, "at": timestamp_key(end)}),
            ("wrong-house", {**match, "household_id": "house-b", "at": inside}),
            ("wrong-type", {**match, "type": "other", "at": inside}),
            ("missing", match),
            ("null", {**match, "at": None}),
            ("array", {**match, "at": [inside]}),
            ("number", {**match, "at": 1}),
        ]
        for key, data in non_matching:
            client.put(Document(f"sample-{key}", data))
        result = client.query(
            {"type": "sample", "household_id": "house-a"},
            interval=TimestampRange("at", start, end),
        )
        assert sorted(result, key=lambda doc: doc.document_id) == [
            first,
            second,
        ]

    def test_query_empty_timestamp_interval(
        self, client: DocumentClient
    ) -> None:
        """R-BICEP: Boundary."""
        start = datetime(2027, 1, 1, tzinfo=UTC)
        client.put(
            Document("sample-1", {"type": "sample", "at": timestamp_key(start)})
        )
        assert (
            client.query(
                {"type": "sample"}, interval=TimestampRange("at", start, start)
            )
            == []
        )

    def test_query_timestamp_range_returns_all_matches(
        self, client: DocumentClient
    ) -> None:
        """R-BICEP: Boundary."""
        start = datetime(2027, 1, 1, tzinfo=UTC)
        documents = [
            client.put(
                Document(
                    f"sample-{index}",
                    {
                        "type": "sample",
                        "at": timestamp_key(start + timedelta(seconds=index)),
                    },
                )
            )
            for index in range(35)
        ]
        result = client.query(
            {"type": "sample"},
            interval=TimestampRange("at", start, start + timedelta(minutes=1)),
        )
        assert {doc.document_id for doc in result} == {
            doc.document_id for doc in documents
        }
