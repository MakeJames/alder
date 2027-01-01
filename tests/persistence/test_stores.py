"""Test domain stores using the in-memory document client."""

from unittest.mock import Mock

import pytest

from alder.persistence.client import DocumentClient
from alder.persistence.document import Document
from alder.persistence.mapping import DocumentMappingError
from alder.persistence.memory import InMemoryDocumentClient
from alder.persistence.stores import HouseholdStore
from tests.identifiers import sample_id
from tests.persistence.store_contract import DomainStoreContract


class TestMemoryDomainStores(DomainStoreContract):
    """Run the shared store contract against a fresh memory client."""

    @pytest.fixture
    def client(self) -> DocumentClient:
        """Return an empty in-memory document store."""
        return InMemoryDocumentClient()


def test_missing_stored_revision() -> None:
    """R-BICEP: Error."""
    client = Mock(spec=DocumentClient)
    client.get.return_value = Document(
        sample_id("household-1"),
        {"type": "household", "schema_version": 1, "name": "Home"},
    )
    with pytest.raises(DocumentMappingError, match="missing revision"):
        HouseholdStore(client).get(sample_id("household-1"))
