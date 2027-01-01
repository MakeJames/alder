"""Test local domain fixture hydration."""

from datetime import timedelta

from alder.domain.activity import Activity
from alder.domain.event import Event
from alder.persistence.journal import EventJournal
from alder.persistence.memory import InMemoryDocumentClient
from alder.persistence.stores import (
    ActivityStore,
    HouseholdStore,
    MemberStore,
    SpaceStore,
)
from local_data import ACTIVITIES, EVENTS, HOUSEHOLDS, MEMBERS, SPACES
from scripts.fixture_loader import domain_documents, event_documents


def test_domain_fixture_documents() -> None:
    """R-BICEP: Cross-check."""
    documents = domain_documents()
    expected = (
        len(HOUSEHOLDS)
        + len(MEMBERS)
        + len(SPACES)
        + len(ACTIVITIES)
        + len(EVENTS)
    )
    assert len(documents) == expected
    assert len({document.document_id for document in documents}) == expected
    assert all(document.revision is None for document in documents)


def test_hydrate_domain_fixtures() -> None:
    """R-BICEP: Cross-check."""
    client = InMemoryDocumentClient(domain_documents())
    expected_activities = [
        Activity.model_validate(row, extra="forbid") for row in ACTIVITIES
    ]
    for household in HOUSEHOLDS:
        identifier = household["household_id"]
        store = HouseholdStore(client)
        assert store.get(identifier).model.name == household["name"]

        spaces = SpaceStore(client, identifier)
        assert {entry.model.space_id for entry in spaces.list()} == {
            row["space_id"]
            for row in SPACES
            if row["household_id"] == identifier
        }
        activities = ActivityStore(client, identifier)
        assert {entry.model.activity_id for entry in activities.list()} == {
            model.activity_id
            for model in expected_activities
            if model.household_id == identifier
        }
        for activity in activities.list():
            assert [
                entry.model.space_id
                for entry in spaces.fetch(activity.model.space_ids)
            ] == activity.model.space_ids

    members = MemberStore(client)
    assert [
        entry.model.member_id
        for entry in members.fetch([row["member_id"] for row in MEMBERS])
    ] == [row["member_id"] for row in MEMBERS]


def test_hydrate_event_fixtures() -> None:
    """R-BICEP: Cross-check."""
    client = InMemoryDocumentClient(domain_documents())
    events = [Event.model_validate(row, extra="forbid") for row in EVENTS]
    for household in HOUSEHOLDS:
        identifier = household["household_id"]
        journal = EventJournal(client, identifier)
        expected = sorted(
            (event for event in events if event.household_id == identifier),
            key=lambda event: (event.effective, event.event_id),
        )
        assert (
            journal.list(
                since=min(event.effective for event in events),
                before=max(event.effective for event in events)
                + timedelta(microseconds=1),
            )
            == expected
        )
        for event in expected:
            assert journal.append(event) == event


def test_event_fixtures_store_utc_timestamps() -> None:
    """R-BICEP: Cross-check."""
    for document in event_documents():
        created = document.data["created"]
        assert isinstance(created, str)
        assert created.endswith("Z")
        occurred = document.data["occurred"]
        if occurred is not None:
            assert isinstance(occurred, str)
            assert occurred.endswith("Z")
