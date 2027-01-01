"""Check persistence logging levels and privacy."""

from dataclasses import replace

import pytest
from structlog.testing import capture_logs

from alder.domain.household import Household, Space
from alder.persistence.document import Document
from alder.persistence.errors import (
    DocumentConflictError,
    DocumentNotFoundError,
)
from alder.persistence.journal import EventJournal
from alder.persistence.mapping import DocumentMappingError
from alder.persistence.memory import InMemoryDocumentClient
from alder.persistence.stores import HouseholdStore, SpaceStore
from tests.identifiers import sample_id
from tests.persistence.journal_contract import example_event


def test_client_initialisation_logged() -> None:
    """R-BICEP: Right."""
    with capture_logs() as logs:
        InMemoryDocumentClient([Document(sample_id("space-1"), {})])
    assert any(entry["log_level"] == "info" for entry in logs)


@pytest.mark.parametrize(
    ("operation", "args", "level"),
    [
        ("check", (sample_id("space-1"),), "debug"),
        ("get", (sample_id("space-1"),), "debug"),
        ("fetch", ([sample_id("space-1")],), "debug"),
        ("query", ({"type": "space"},), "debug"),
        ("put", (Document(sample_id("space-2"), {}),), "info"),
    ],
)
def test_client_operation_logged(
    operation: str, args: tuple[object, ...], level: str
) -> None:
    """R-BICEP: Right."""
    client = InMemoryDocumentClient(
        [Document(sample_id("space-1"), {"type": "space"})]
    )
    with capture_logs() as logs:
        getattr(client, operation)(*args)
    assert any(entry["log_level"] == level for entry in logs)


def test_missing_document_logged() -> None:
    """R-BICEP: Error."""
    client = InMemoryDocumentClient()
    with capture_logs() as logs, pytest.raises(DocumentNotFoundError):
        client.get(sample_id("space-1"))
    assert any(entry["log_level"] == "debug" for entry in logs)
    assert not any(
        entry["log_level"] in {"warning", "error", "critical"} for entry in logs
    )


def test_store_conflict_logged() -> None:
    """R-BICEP: Error."""
    store = HouseholdStore(InMemoryDocumentClient())
    home = Household(household_id=sample_id("household-1"), name="Home")
    store.put(home)
    with capture_logs() as logs, pytest.raises(DocumentConflictError):
        store.put(home)
    assert any(entry["log_level"] == "warning" for entry in logs)


def test_household_scope_violation_logged() -> None:
    """R-BICEP: Error."""
    client = InMemoryDocumentClient()
    HouseholdStore(client).put(
        Household(household_id=sample_id("household-1"), name="Home")
    )
    SpaceStore(client, sample_id("household-1")).put(
        Space(
            space_id=sample_id("space-1"),
            household_id=sample_id("household-1"),
            display_name="Kitchen",
        )
    )
    with capture_logs() as logs, pytest.raises(DocumentNotFoundError):
        SpaceStore(client, sample_id("household-2")).get(sample_id("space-1"))
    assert any(entry["log_level"] == "warning" for entry in logs)


def test_event_retry_is_not_a_warning() -> None:
    """R-BICEP: Right."""
    client = InMemoryDocumentClient()
    HouseholdStore(client).put(
        Household(household_id=sample_id("household-1"), name="Home")
    )
    journal = EventJournal(client, sample_id("household-1"))
    event = example_event()
    journal.append(event)
    with capture_logs() as logs:
        journal.append(event)
    assert any(entry["log_level"] == "debug" for entry in logs)
    assert not any(
        entry["log_level"] in {"warning", "error", "critical"} for entry in logs
    )


def test_conflicting_event_logged() -> None:
    """R-BICEP: Error."""
    client = InMemoryDocumentClient()
    HouseholdStore(client).put(
        Household(household_id=sample_id("household-1"), name="Home")
    )
    journal = EventJournal(client, sample_id("household-1"))
    event = example_event()
    journal.append(event)
    with capture_logs() as logs, pytest.raises(DocumentConflictError):
        journal.append(event.model_copy(update={"name": "A different event"}))
    assert any(entry["log_level"] == "warning" for entry in logs)


def test_client_logs_exclude_sensitive_values() -> None:
    """R-BICEP: Cross-check."""
    identifier = "member-private-identifier"
    email = "private@example.invalid"
    selector = "private_field_marker"
    revision = "private_revision_marker"
    incoming = Document(identifier, {selector: email})
    with capture_logs() as logs:
        client = InMemoryDocumentClient([incoming])
        stored = client.get(identifier)
        client.check(identifier)
        client.fetch([identifier])
        client.query({selector: email})
        client.put(stored)
        with pytest.raises(DocumentConflictError):
            client.put(replace(stored, revision=revision))
        with pytest.raises(DocumentNotFoundError):
            client.get("private_missing_identifier")
    rendered = repr(logs)
    for secret in (
        identifier,
        email,
        selector,
        revision,
        stored.revision,
        "private_missing_identifier",
    ):
        assert secret is not None
        assert secret not in rendered


def test_corrupt_stored_data_logged_without_private_fields() -> None:
    """R-BICEP: Error."""
    identifier = sample_id("household-1")
    name = "Private Household Name"
    invalid_timezone = "private@example.invalid"
    client = InMemoryDocumentClient(
        [
            Document(
                identifier,
                {
                    "type": "household",
                    "schema_version": 1,
                    "name": name,
                    "timezone": invalid_timezone,
                },
            )
        ]
    )
    with capture_logs() as logs, pytest.raises(DocumentMappingError):
        HouseholdStore(client).get(identifier)
    assert any(entry["log_level"] == "error" for entry in logs)
    for secret in (name, invalid_timezone):
        assert secret not in repr(logs)


def test_event_validation_logs_exclude_private_fields() -> None:
    """R-BICEP: Error."""
    identifier = sample_id("event-1")
    name = "Private event name"
    description = "Private event description"
    client = InMemoryDocumentClient()
    journal = EventJournal(client, sample_id("household-1"))
    event = example_event(identifier).model_copy(
        update={
            "linked_event_id": identifier,
            "name": name,
            "description": description,
        }
    )
    with capture_logs() as logs, pytest.raises(DocumentMappingError):
        journal.append(event)
    assert any(entry["log_level"] == "warning" for entry in logs)
    assert name not in repr(logs)
    assert description not in repr(logs)


def test_malformed_identifier_is_not_logged() -> None:
    """R-BICEP: Error."""
    identifier = "household-private-identifier"
    document = Document(
        identifier,
        {
            "type": "household",
            "schema_version": 1,
            "name": "Home",
            "timezone": "Invalid/Timezone",
        },
    )
    client = InMemoryDocumentClient([document])
    with capture_logs() as logs, pytest.raises(DocumentMappingError):
        HouseholdStore(client).get(identifier)
    assert any(entry["log_level"] == "error" for entry in logs)
    assert identifier not in repr(logs)
