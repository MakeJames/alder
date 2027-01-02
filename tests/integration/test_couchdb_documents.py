"""Exercise the direct document contract against the real CouchDB service."""

from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Barrier

import httpx2
import pytest

from alder.persistence.couchdb import (
    CouchDBConfig,
    CouchDBDocumentClient,
    open_couchdb,
)
from alder.persistence.document import Document
from alder.persistence.errors import (
    DocumentConflictError,
    DocumentNotFoundError,
    DocumentTransportError,
)
from tests.persistence.contract import DirectOperationsContract

pytestmark = pytest.mark.integration


class TestCouchDBDirectOperations(DirectOperationsContract):
    """Run the shared direct operations against an isolated database."""

    @pytest.fixture
    def client(
        self, couchdb_member: CouchDBConfig
    ) -> Iterator[CouchDBDocumentClient]:
        """Open a connection to a fresh disposable database."""
        with open_couchdb(couchdb_member) as client:
            yield client


def test_couchdb_document_structure(
    couchdb_admin: httpx2.Client, couchdb_member: CouchDBConfig
) -> None:
    """R-BICEP: Cross-check."""
    with open_couchdb(couchdb_member) as client:
        stored = client.put(
            Document("record", {"name": "Home", "_id": "payload-id"})
        )
    response = couchdb_admin.get(f"{couchdb_member.database}/record")
    response.raise_for_status()
    assert response.json() == {
        "_id": stored.document_id,
        "_rev": stored.revision,
        "data": stored.data,
    }


def test_couchdb_escaped_identifier(couchdb_member: CouchDBConfig) -> None:
    """R-BICEP: Boundary."""
    with open_couchdb(couchdb_member) as client:
        stored = client.put(Document("room/a ?#% café", {"value": 1}))
        assert client.check(stored.document_id)
        assert client.get(stored.document_id) == stored
        assert client.fetch([stored.document_id]) == [stored]


def test_couchdb_deleted_document(
    couchdb_admin: httpx2.Client, couchdb_member: CouchDBConfig
) -> None:
    """R-BICEP: Error."""
    with open_couchdb(couchdb_member) as client:
        stored = client.put(Document("record", {}))
        couchdb_admin.delete(
            f"{couchdb_member.database}/record",
            params={"rev": stored.revision},
        ).raise_for_status()
        assert not client.check(stored.document_id)
        with pytest.raises(DocumentNotFoundError):
            client.get(stored.document_id)
        with pytest.raises(DocumentNotFoundError):
            client.fetch([stored.document_id])


def test_couchdb_database_removed(
    couchdb_admin: httpx2.Client, couchdb_member: CouchDBConfig
) -> None:
    """R-BICEP: Error."""
    with open_couchdb(couchdb_member) as client:
        couchdb_admin.delete(couchdb_member.database).raise_for_status()
        with pytest.raises(DocumentTransportError):
            client.check("missing")
        with pytest.raises(DocumentTransportError):
            client.get("missing")
        with pytest.raises(DocumentTransportError):
            client.fetch(["missing"])


def test_couchdb_two_connections_share_records(
    couchdb_member: CouchDBConfig,
) -> None:
    """R-BICEP: Cross-check."""
    with (
        open_couchdb(couchdb_member) as first,
        open_couchdb(couchdb_member) as second,
    ):
        original = first.put(Document("record", {"name": "Home"}))
        assert second.get(original.document_id) == original
        updated = second.put(replace(original, data={"name": "Renamed"}))
        assert first.get(original.document_id) == updated


def test_concurrent_couchdb_replacement(couchdb_member: CouchDBConfig) -> None:
    """R-BICEP: Error."""
    barrier = Barrier(2, timeout=5)
    with (
        open_couchdb(couchdb_member) as first,
        open_couchdb(couchdb_member) as second,
    ):
        original = first.put(Document("record", {"name": "Home"}))

        def write(client: CouchDBDocumentClient, name: str) -> Document | None:
            barrier.wait()
            try:
                return client.put(replace(original, data={"name": name}))
            except DocumentConflictError:
                return None

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = [
                pool.submit(write, first, "Hall"),
                pool.submit(write, second, "Kitchen"),
            ]
            stored = [result.result() for result in results]
        assert stored.count(None) == 1
        assert first.get(original.document_id) in stored


def test_update_missing_document_with_valid_revision(
    couchdb_member: CouchDBConfig,
) -> None:
    """R-BICEP: Error."""
    with open_couchdb(couchdb_member) as client:
        existing = client.put(Document("existing", {}))
        with pytest.raises(DocumentConflictError):
            client.put(Document("missing", {}, existing.revision))
        assert not client.check("missing")


def test_deletion_between_guard_and_replacement(
    couchdb_admin: httpx2.Client,
    couchdb_member: CouchDBConfig,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """R-BICEP: Error."""
    with open_couchdb(couchdb_member) as client:
        original = client.put(Document("record", {}))
        exists = client._exists

        def delete_after_guard(path: str, operation: str) -> tuple[bool, float]:
            result = exists(path, operation)
            couchdb_admin.delete(
                f"{couchdb_member.database}/record",
                params={"rev": original.revision},
            ).raise_for_status()
            return result

        with monkeypatch.context() as patch:
            patch.setattr(client, "_exists", delete_after_guard)
            with pytest.raises(DocumentConflictError):
                client.put(replace(original, data={"name": "Changed"}))
        assert not client.check(original.document_id)
