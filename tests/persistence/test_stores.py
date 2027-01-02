"""Test domain stores using the in-memory document client."""

from datetime import UTC, datetime
from unittest.mock import Mock

import pytest

from alder.domain.membership import Member, Membership, MembershipEvent
from alder.persistence.client import DocumentClient
from alder.persistence.document import Document
from alder.persistence.errors import DocumentNotFoundError
from alder.persistence.mapping import (
    MEMBER_MAPPER,
    MEMBERSHIP_MAPPER,
    DocumentMappingError,
)
from alder.persistence.memory import InMemoryDocumentClient
from alder.persistence.stores import HouseholdStore, MemberStore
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


def test_member_context_selects_only_membership_records() -> None:
    """R-BICEP: Cross-check."""
    member = Member.create(name="Person")
    client = Mock(
        spec=DocumentClient,
        wraps=InMemoryDocumentClient([MEMBER_MAPPER.to_document(member)]),
    )
    MemberStore(client).context(
        member.member_id, at=datetime(2027, 1, 1, tzinfo=UTC)
    )
    client.get.assert_called_once_with(member.member_id)
    client.query.assert_called_once_with(
        {"type": "membership", "member_id": member.member_id}
    )


def test_member_context_rejects_out_of_scope_result() -> None:
    """R-BICEP: Error."""
    member = Member.create(name="Person")
    other = Membership.create(
        household_id=sample_id("household-1"),
        member_id=sample_id("member-2"),
        membership_event=MembershipEvent.JOINED,
        event_date=datetime(2027, 1, 1, tzinfo=UTC),
    )
    client = Mock(
        spec=DocumentClient,
        wraps=InMemoryDocumentClient([MEMBER_MAPPER.to_document(member)]),
    )
    client.query.return_value = [MEMBERSHIP_MAPPER.to_document(other)]
    with pytest.raises(DocumentNotFoundError):
        MemberStore(client).context(member.member_id, at=other.event_date)


def test_member_context_rejects_incorrect_member() -> None:
    """R-BICEP: Error."""
    member = Member.create(name="Other")
    client = Mock(spec=DocumentClient)
    client.get.return_value = InMemoryDocumentClient(
        [MEMBER_MAPPER.to_document(member)]
    ).get(member.member_id)
    with pytest.raises(DocumentNotFoundError):
        MemberStore(client).context(
            sample_id("member-absent"), at=datetime(2027, 1, 1, tzinfo=UTC)
        )
    client.query.assert_not_called()
