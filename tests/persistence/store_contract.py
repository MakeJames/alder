"""Shared domain store tests for document client implementations."""

from datetime import UTC, date, datetime, timedelta

import pytest

from alder.domain.activity import Activity
from alder.domain.calendar import CalendarEntry
from alder.domain.household import Household, Space
from alder.domain.membership import Member, Membership, MembershipEvent
from alder.persistence.client import DocumentClient
from alder.persistence.document import Document
from alder.persistence.errors import (
    DocumentConflictError,
    DocumentNotFoundError,
)
from alder.persistence.mapping import DocumentMappingError
from alder.persistence.stores import (
    ActivityStore,
    CalendarStore,
    HouseholdStore,
    MembershipStore,
    MemberStore,
    SpaceStore,
)
from tests.identifiers import sample_id
from tests.persistence.journal_contract import EventJournalContract


def _household(
    client: DocumentClient, identifier: str = sample_id("household-1")
) -> str:
    HouseholdStore(client).put(
        Household(household_id=identifier, name=identifier)
    )
    return identifier


def _calendar(
    household_id: str, *, space_ids: list[str] | None = None
) -> CalendarEntry:
    return CalendarEntry.create(
        household_id=household_id,
        name="Visit",
        event_date=date(2027, 1, 2),
        created=datetime(2027, 1, 1, tzinfo=UTC),
        duration=timedelta(hours=1),
        space_ids=space_ids or [],
    )


def _membership(household_id: str, member_id: str) -> Membership:
    return Membership.create(
        household_id=household_id,
        member_id=member_id,
        membership_event=MembershipEvent.JOINED,
        event_date=datetime(2027, 1, 1, tzinfo=UTC),
    )


class DomainStoreContract(EventJournalContract):
    """Run domain store tests using a fresh client fixture."""

    def test_household_round_trip(self, client: DocumentClient) -> None:
        """R-BICEP: Inverse."""
        store = HouseholdStore(client)
        model = Household(household_id=sample_id("household-1"), name="Home")
        stored = store.put(model)
        assert stored.model == model
        assert stored.revision
        assert store.get(model.household_id) == stored

    def test_member_round_trip(self, client: DocumentClient) -> None:
        """R-BICEP: Inverse."""
        store = MemberStore(client)
        model = Member(
            member_id=sample_id("member-1"),
            name="Member",
            email="member@example.com",
        )
        stored = store.put(model)
        assert store.get(model.member_id) == stored
        assert stored.model == model

    def test_household_replacement(self, client: DocumentClient) -> None:
        """R-BICEP: Right."""
        store = HouseholdStore(client)
        original = store.put(
            Household(household_id=sample_id("household-1"), name="Home")
        )
        model = original.model.model_copy(update={"name": "Renamed"})
        updated = store.put(model, original.revision)
        assert updated.model.name == "Renamed"
        assert updated.revision != original.revision
        assert store.get(model.household_id) == updated

    def test_stale_replacement(self, client: DocumentClient) -> None:
        """R-BICEP: Error."""
        store = HouseholdStore(client)
        original = store.put(
            Household(household_id=sample_id("household-1"), name="Home")
        )
        updated = store.put(
            original.model.model_copy(update={"name": "Updated"}),
            original.revision,
        )
        with pytest.raises(DocumentConflictError):
            store.put(original.model, original.revision)
        assert store.get(sample_id("household-1")) == updated

    def test_bulk_member_retrieval(self, client: DocumentClient) -> None:
        """R-BICEP: Boundary."""
        store = MemberStore(client)
        first = store.put(Member(member_id=sample_id("member-1"), name="First"))
        second = store.put(
            Member(member_id=sample_id("member-2"), name="Second")
        )
        assert store.fetch(
            [
                sample_id("member-2"),
                sample_id("member-1"),
                sample_id("member-2"),
            ]
        ) == [
            second,
            first,
            second,
        ]

    def test_missing_member(self, client: DocumentClient) -> None:
        """R-BICEP: Error."""
        with pytest.raises(DocumentNotFoundError) as error:
            MemberStore(client).get(sample_id("member-absent"))
        assert error.value.document_id == sample_id("member-absent")

    def test_empty_bulk_member_retrieval(self, client: DocumentClient) -> None:
        """R-BICEP: Boundary."""
        assert MemberStore(client).fetch([]) == []

    def test_space_round_trip(self, client: DocumentClient) -> None:
        """R-BICEP: Inverse."""
        household_id = _household(client)
        store = SpaceStore(client, household_id)
        model = Space(
            space_id=sample_id("space-1"),
            household_id=household_id,
            display_name="Kitchen",
        )
        stored = store.put(model)
        assert stored.model == model
        assert store.get(model.space_id) == stored

    def test_activity_round_trip(self, client: DocumentClient) -> None:
        """R-BICEP: Inverse."""
        household_id = _household(client)
        SpaceStore(client, household_id).put(
            Space(
                space_id=sample_id("space-1"),
                household_id=household_id,
                display_name="Kitchen",
            )
        )
        store = ActivityStore(client, household_id)
        model = Activity(
            activity_id=sample_id("activity-1"),
            household_id=household_id,
            name="Reset kitchen",
            space_ids=[sample_id("space-1")],
        )
        stored = store.put(model)
        assert stored.model == model
        assert store.get(model.activity_id) == stored

    def test_household_scoped_list(self, client: DocumentClient) -> None:
        """R-BICEP: Right."""
        first_household = _household(client)
        second_household = _household(client, sample_id("household-2"))
        store = SpaceStore(client, first_household)
        first = store.put(
            Space(
                space_id=sample_id("space-1"),
                household_id=first_household,
                display_name="Kitchen",
            )
        )
        SpaceStore(client, second_household).put(
            Space(
                space_id=sample_id("space-2"),
                household_id=second_household,
                display_name="Hall",
            )
        )
        ActivityStore(client, first_household).put(
            Activity(
                activity_id=sample_id("activity-1"),
                household_id=first_household,
                name="Reset",
            )
        )
        assert store.list() == [first]

    def test_empty_household_list(self, client: DocumentClient) -> None:
        """R-BICEP: Boundary."""
        assert ActivityStore(client, _household(client)).list() == []

    def test_other_household_get(self, client: DocumentClient) -> None:
        """R-BICEP: Error."""
        first_household = _household(client)
        second_household = _household(client, sample_id("household-2"))
        SpaceStore(client, second_household).put(
            Space(
                space_id=sample_id("space-1"),
                household_id=second_household,
                display_name="Hall",
            )
        )
        with pytest.raises(DocumentNotFoundError) as error:
            SpaceStore(client, first_household).get(sample_id("space-1"))
        assert error.value.document_id == sample_id("space-1")

    def test_other_household_fetch(self, client: DocumentClient) -> None:
        """R-BICEP: Error."""
        first_household = _household(client)
        second_household = _household(client, sample_id("household-2"))
        SpaceStore(client, first_household).put(
            Space(
                space_id=sample_id("space-1"),
                household_id=first_household,
                display_name="Kitchen",
            )
        )
        SpaceStore(client, second_household).put(
            Space(
                space_id=sample_id("space-2"),
                household_id=second_household,
                display_name="Hall",
            )
        )
        with pytest.raises(DocumentNotFoundError) as error:
            SpaceStore(client, first_household).fetch(
                [sample_id("space-1"), sample_id("space-2")]
            )
        assert error.value.document_id == sample_id("space-2")

    def test_other_household_write(self, client: DocumentClient) -> None:
        """R-BICEP: Error."""
        first_household = _household(client)
        second_household = _household(client, sample_id("household-2"))
        space = Space(
            space_id=sample_id("space-1"),
            household_id=second_household,
            display_name="Hall",
        )
        with pytest.raises(ValueError, match="belongs to another household"):
            SpaceStore(client, first_household).put(space)
        assert not client.check(sample_id("space-1"))

    def test_missing_household_reference(self, client: DocumentClient) -> None:
        """R-BICEP: Error."""
        space = Space(
            space_id=sample_id("space-1"),
            household_id=sample_id("household-absent"),
            display_name="Kitchen",
        )
        with pytest.raises(DocumentNotFoundError) as error:
            SpaceStore(client, space.household_id).put(space)
        assert error.value.document_id == space.household_id
        assert not client.check(space.space_id)

    def test_missing_activity_space_reference(
        self, client: DocumentClient
    ) -> None:
        """R-BICEP: Error."""
        household_id = _household(client)
        activity = Activity(
            activity_id=sample_id("activity-1"),
            household_id=household_id,
            name="Reset",
            space_ids=[sample_id("space-absent")],
        )
        with pytest.raises(DocumentNotFoundError) as error:
            ActivityStore(client, household_id).put(activity)
        assert error.value.document_id == sample_id("space-absent")
        assert not client.check(activity.activity_id)

    def test_other_household_space_reference(
        self, client: DocumentClient
    ) -> None:
        """R-BICEP: Error."""
        first = _household(client)
        second = _household(client, sample_id("household-2"))
        SpaceStore(client, second).put(
            Space(
                space_id=sample_id("space-1"),
                household_id=second,
                display_name="Hall",
            )
        )
        activity = Activity(
            activity_id=sample_id("activity-1"),
            household_id=first,
            name="Reset",
            space_ids=[sample_id("space-1")],
        )
        with pytest.raises(DocumentNotFoundError) as error:
            ActivityStore(client, first).put(activity)
        assert error.value.document_id == sample_id("space-1")
        assert not client.check(activity.activity_id)

    def test_mapping_failure(self, client: DocumentClient) -> None:
        """R-BICEP: Error."""
        client.put(
            Document(
                sample_id("household-1"),
                {"type": "household", "schema_version": 2, "name": "Home"},
            )
        )
        with pytest.raises(
            DocumentMappingError, match="unsupported schema version"
        ):
            HouseholdStore(client).get(sample_id("household-1"))

    def test_other_household_replacement(self, client: DocumentClient) -> None:
        """R-BICEP: Error."""
        first = _household(client)
        second = _household(client, sample_id("household-2"))
        source = SpaceStore(client, first).put(
            Space(
                space_id=sample_id("space-1"),
                household_id=first,
                display_name="Kitchen",
            )
        )
        replacement = Space(
            space_id=sample_id("space-1"),
            household_id=second,
            display_name="Hall",
        )
        with pytest.raises(DocumentNotFoundError) as error:
            SpaceStore(client, second).put(replacement, source.revision)
        assert error.value.document_id == sample_id("space-1")
        assert SpaceStore(client, first).get(sample_id("space-1")) == source

    def test_space_replacement(self, client: DocumentClient) -> None:
        """R-BICEP: Right."""
        household_id = _household(client)
        store = SpaceStore(client, household_id)
        stored = store.put(
            Space(
                space_id=sample_id("space-1"),
                household_id=household_id,
                display_name="Kitchen",
            )
        )
        replacement = stored.model.model_copy(update={"display_name": "Hall"})
        updated = store.put(replacement, stored.revision)
        assert updated.model == replacement
        assert updated.revision != stored.revision

    def test_replacement_of_missing_space(self, client: DocumentClient) -> None:
        """R-BICEP: Error."""
        household_id = _household(client)
        store = SpaceStore(client, household_id)
        space = Space(
            space_id=sample_id("space-absent"),
            household_id=household_id,
            display_name="Hall",
        )
        with pytest.raises(DocumentConflictError) as error:
            store.put(space, "opaque")
        assert error.value.document_id == space.space_id
        assert not client.check(space.space_id)

    def test_household_discovery(self, client: DocumentClient) -> None:
        """R-BICEP: Right."""
        first = _household(client)
        second = _household(client, sample_id("household-2"))
        MemberStore(client).put(Member.create(name="Person"))
        assert {
            item.model.household_id for item in HouseholdStore(client).list()
        } == {first, second}

    def test_empty_household_discovery(self, client: DocumentClient) -> None:
        """R-BICEP: Boundary."""
        assert HouseholdStore(client).list() == []

    def test_calendar_round_trip(self, client: DocumentClient) -> None:
        """R-BICEP: Inverse."""
        household = _household(client)
        space = Space.create(household_id=household, display_name="Kitchen")
        SpaceStore(client, household).put(space)
        store = CalendarStore(client, household)
        entry = _calendar(household, space_ids=[space.space_id])
        stored = store.put(entry)
        assert stored.model == entry
        assert store.get(entry.calendar_id) == stored
        assert store.fetch([entry.calendar_id, entry.calendar_id]) == [
            stored,
            stored,
        ]
        assert store.list() == [stored]

    def test_calendar_replacement(self, client: DocumentClient) -> None:
        """R-BICEP: Right."""
        household = _household(client)
        store = CalendarStore(client, household)
        original = store.put(_calendar(household))
        original.model.name = "Renamed visit"
        updated = store.put(original.model, original.revision)
        assert updated.revision != original.revision
        assert store.get(original.model.calendar_id) == updated

    def test_calendar_missing_space(self, client: DocumentClient) -> None:
        """R-BICEP: Error."""
        household = _household(client)
        entry = _calendar(household, space_ids=[sample_id("space-missing")])
        with pytest.raises(DocumentNotFoundError):
            CalendarStore(client, household).put(entry)
        assert not client.check(entry.calendar_id)

    def test_calendar_other_household_space(
        self, client: DocumentClient
    ) -> None:
        """R-BICEP: Error."""
        first = _household(client)
        second = _household(client, sample_id("household-2"))
        space = Space.create(household_id=second, display_name="Hall")
        SpaceStore(client, second).put(space)
        entry = _calendar(first, space_ids=[space.space_id])
        with pytest.raises(DocumentNotFoundError):
            CalendarStore(client, first).put(entry)
        assert not client.check(entry.calendar_id)

    def test_calendar_scope(self, client: DocumentClient) -> None:
        """R-BICEP: Right."""
        first = _household(client)
        second = _household(client, sample_id("household-2"))
        entry = _calendar(second)
        CalendarStore(client, second).put(entry)
        store = CalendarStore(client, first)
        assert store.list() == []
        with pytest.raises(DocumentNotFoundError):
            store.get(entry.calendar_id)

    def test_membership_round_trip(self, client: DocumentClient) -> None:
        """R-BICEP: Inverse."""
        household = _household(client)
        member = Member.create(name="Person")
        MemberStore(client).put(member)
        store = MembershipStore(client, household)
        event = _membership(household, member.member_id)
        stored = store.put(event)
        assert stored.model == event
        assert store.get(event.membership_id) == stored
        assert store.fetch([event.membership_id]) == [stored]
        assert store.list() == [stored]

    def test_membership_append_only(self, client: DocumentClient) -> None:
        """R-BICEP: Error."""
        household = _household(client)
        member = Member.create(name="Person")
        MemberStore(client).put(member)
        store = MembershipStore(client, household)
        original = store.put(_membership(household, member.member_id))
        changed = original.model.model_copy(
            update={"membership_event": MembershipEvent.LEFT}
        )
        with pytest.raises(ValueError, match="immutable"):
            store.put(changed, original.revision)
        with pytest.raises(DocumentConflictError):
            store.put(changed)
        assert store.get(original.model.membership_id) == original

    def test_membership_history(self, client: DocumentClient) -> None:
        """R-BICEP: Right."""
        household = _household(client)
        member = Member.create(name="Person")
        MemberStore(client).put(member)
        store = MembershipStore(client, household)
        joined = store.put(_membership(household, member.member_id))
        left = store.put(
            Membership.create(
                household_id=household,
                member_id=member.member_id,
                membership_event=MembershipEvent.LEFT,
                event_date=datetime(2027, 1, 2, tzinfo=UTC),
            )
        )
        assert {item.model.membership_id for item in store.list()} == {
            joined.model.membership_id,
            left.model.membership_id,
        }

    def test_membership_missing_member(self, client: DocumentClient) -> None:
        """R-BICEP: Error."""
        household = _household(client)
        event = _membership(household, sample_id("member-missing"))
        with pytest.raises(DocumentNotFoundError):
            MembershipStore(client, household).put(event)
        assert not client.check(event.membership_id)

    def test_membership_scope(self, client: DocumentClient) -> None:
        """R-BICEP: Right."""
        first = _household(client)
        second = _household(client, sample_id("household-2"))
        member = Member.create(name="Person")
        MemberStore(client).put(member)
        event = _membership(second, member.member_id)
        MembershipStore(client, second).put(event)
        store = MembershipStore(client, first)
        assert store.list() == []
        with pytest.raises(DocumentNotFoundError):
            store.get(event.membership_id)

    def test_member_membership_history(self, client: DocumentClient) -> None:
        """R-BICEP: Right."""
        home = _household(client)
        other = _household(client, sample_id("household-2"))
        members = MemberStore(client)
        member = members.put(Member.create(name="Person")).model
        other_member = members.put(Member.create(name="Other")).model
        first = MembershipStore(client, home).put(
            _membership(home, member.member_id)
        )
        second = MembershipStore(client, other).put(
            _membership(other, member.member_id)
        )
        MembershipStore(client, other).put(
            _membership(other, other_member.member_id)
        )
        history = members.memberships(member.member_id)
        assert {record.model.membership_id for record in history} == {
            first.model.membership_id,
            second.model.membership_id,
        }

    def test_member_visibility(self, client: DocumentClient) -> None:
        """R-BICEP: Right."""
        home = _household(client)
        other = _household(client, sample_id("household-2"))
        members = MemberStore(client)
        member = members.put(Member.create(name="Person")).model
        other_member = members.put(Member.create(name="Other")).model
        first = MembershipStore(client, home).put(
            _membership(home, member.member_id)
        )
        MembershipStore(client, other).put(
            _membership(other, other_member.member_id)
        )
        context = members.context(member.member_id, at=first.model.event_date)
        assert context.member_id == member.member_id
        assert context.household_ids == {home}

    def test_member_visibility_no_membership(
        self, client: DocumentClient
    ) -> None:
        """R-BICEP: Boundary."""
        members = MemberStore(client)
        member = members.put(Member.create(name="Person")).model
        assert not members.context(
            member.member_id, at=datetime(2027, 1, 1, tzinfo=UTC)
        ).household_ids

    def test_member_visibility_unknown_member(
        self, client: DocumentClient
    ) -> None:
        """R-BICEP: Error."""
        with pytest.raises(DocumentNotFoundError):
            MemberStore(client).context(
                sample_id("member-absent"), at=datetime(2027, 1, 1, tzinfo=UTC)
            )
