"""Test local domain fixture hydration."""

from datetime import datetime, timedelta

import pytest

from alder.persistence.fixtures import fixture_id
from alder.persistence.journal import EventJournal
from alder.persistence.memory import InMemoryDocumentClient
from alder.persistence.stores import (
    ActivityStore,
    CalendarStore,
    HouseholdStore,
    MembershipStore,
    MemberStore,
    SpaceStore,
)
from tests.fixtures import (
    domain_documents,
    event_documents,
    load_fixtures,
)


def test_domain_fixture_documents() -> None:
    """R-BICEP: Cross-check."""
    documents = domain_documents()
    fixtures = load_fixtures()
    expected = sum(
        len(records)
        for records in (
            fixtures.households,
            fixtures.members,
            fixtures.memberships,
            fixtures.calendar_entries,
            fixtures.spaces,
            fixtures.activities,
            fixtures.events,
        )
    )
    assert len(documents) == expected
    assert len({document.document_id for document in documents}) == expected
    assert all(document.revision is None for document in documents)


def test_hydrate_domain_fixtures() -> None:
    """R-BICEP: Cross-check."""
    client = InMemoryDocumentClient(domain_documents())
    fixtures = load_fixtures()
    assert {
        item.model.household_id for item in HouseholdStore(client).list()
    } == {household.household_id for household in fixtures.households}
    for household in fixtures.households:
        identifier = household.household_id
        store = HouseholdStore(client)
        assert store.get(identifier).model.name == household.name

        spaces = SpaceStore(client, identifier)
        assert {entry.model.space_id for entry in spaces.list()} == {
            row.space_id
            for row in fixtures.spaces
            if row.household_id == identifier
        }
        activities = ActivityStore(client, identifier)
        assert {entry.model.activity_id for entry in activities.list()} == {
            model.activity_id
            for model in fixtures.activities
            if model.household_id == identifier
        }
        for activity in activities.list():
            assert [
                entry.model.space_id
                for entry in spaces.fetch(activity.model.space_ids)
            ] == activity.model.space_ids

        assert {
            item.model.membership_id: item.model
            for item in MembershipStore(client, identifier).list()
        } == {
            item.membership_id: item
            for item in fixtures.memberships
            if item.household_id == identifier
        }
        assert {
            item.model.calendar_id: item.model
            for item in CalendarStore(client, identifier).list()
        } == {
            item.calendar_id: item
            for item in fixtures.calendar_entries
            if item.household_id == identifier
        }

    members = MemberStore(client)
    assert [
        entry.model.member_id
        for entry in members.fetch([row.member_id for row in fixtures.members])
    ] == [row.member_id for row in fixtures.members]


def test_hydrate_event_fixtures() -> None:
    """R-BICEP: Cross-check."""
    client = InMemoryDocumentClient(domain_documents())
    fixtures = load_fixtures()
    events = fixtures.events
    for household in fixtures.households:
        identifier = household.household_id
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


@pytest.mark.parametrize(
    ("member_key", "at", "expected"),
    [
        (
            "wednesday",
            "2025-09-01T13:14:59Z",
            {fixture_id("household", "addams")},
        ),
        ("wednesday", "2025-09-01T13:15:00Z", set()),
        ("lurch", "2025-11-03T16:20:00Z", set()),
        ("lurch", "2026-02-16T19:05:00Z", {fixture_id("household", "addams")}),
    ],
)
def test_fixture_member_visibility(
    member_key: str, at: str, expected: set[str]
) -> None:
    """R-BICEP: Cross-check."""
    client = InMemoryDocumentClient(domain_documents())
    context = MemberStore(client).context(
        fixture_id("member", member_key),
        at=datetime.fromisoformat(at),
    )
    assert context.household_ids == expected
