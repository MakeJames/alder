"""Test the household module."""

from datetime import datetime
from typing import Optional

import pytest
from pydantic import ValidationError

from alder.domain.household import (
    Household,
    Member,
    Membership,
    MembershipEvent,
    Space,
)


class TestHousehold:
    """Test the Household model."""

    @pytest.mark.parametrize(
        ("household_id", "name", "timezone"),
        [
            pytest.param(
                "household-1",
                "Smith Family",
                "Europe/London",
                id="valid household",
            ),
            pytest.param(
                "household-2",
                "Johnson Family",
                "America/New_York",
                id="valid household",
            ),
            pytest.param(
                "household-3",
                "Williams Family",
                "Asia/Tokyo",
                id="valid household",
            ),
        ],
    )
    def test_household_creation(
        self, household_id: str, name: str, timezone: str
    ) -> None:
        """R-BICEP: Right."""
        household = Household(
            household_id=household_id, name=name, timezone=timezone
        )
        assert household.household_id == household_id
        assert household.name == name
        assert household.tzinfo.key == timezone

    def test_household_creation_no_timezone(self) -> None:
        """R-BICEP: Boundary."""
        household = Household(
            household_id="household-1",
            name="Smith Family",
        )
        assert household.household_id == "household-1"
        assert household.name == "Smith Family"
        assert household.tzinfo.key == "UTC"

    @pytest.mark.parametrize(
        ("household_id", "name", "timezone"),
        [
            pytest.param(
                "", "Smith Family", "Europe/London", id="empty household_id"
            ),
            pytest.param("household-1", "", "Europe/London", id="empty name"),
            pytest.param(
                "household-1", "Smith Family", "", id="empty timezone"
            ),
        ],
    )
    def test_household_creation_invalid(
        self, household_id: str, name: str, timezone: str
    ) -> None:
        """R-BICEP: Boundary."""
        with pytest.raises(ValidationError):
            Household(household_id=household_id, name=name, timezone=timezone)

    @pytest.mark.parametrize(
        ("household_id", "name", "timezone"),
        [
            pytest.param(
                "household-1",
                "Smith Family",
                "Invalid/Timezone",
                id="invalid timezone",
            ),
        ],
    )
    def test_household_creation_invalid_timezone(
        self, household_id: str, name: str, timezone: str
    ) -> None:
        """R-BICEP: Error."""
        with pytest.raises(ValueError, match=f"Invalid timezone: {timezone}"):
            Household(household_id=household_id, name=name, timezone=timezone)

    def test_household_frozen_fields(self) -> None:
        """R-BICEP: Error."""
        household = Household(
            household_id="household-1",
            name="Smith Family",
            timezone="Europe/London",
        )
        with pytest.raises(ValidationError):
            household.household_id = "household-2"

    def test_household_timezone_update(self) -> None:
        """R-BICEP: Right."""
        household = Household(
            household_id="household-1",
            name="Smith Family",
            timezone="Europe/London",
        )
        household.timezone = "America/New_York"
        assert household.tzinfo.key == "America/New_York"

    def test_household_timezone_update_invalid(self) -> None:
        """R-BICEP: Error."""
        household = Household(
            household_id="household-1",
            name="Smith Family",
            timezone="Europe/London",
        )
        with pytest.raises(
            ValueError, match="Invalid timezone: Invalid/Timezone"
        ):
            household.timezone = "Invalid/Timezone"

        assert household.timezone == "Europe/London"
        assert household.tzinfo.key == "Europe/London"


class TestSpace:
    """Test the Space model."""

    def test_space_creation(self) -> None:
        """R-BICEP: Right."""
        space = Space(
            space_id="space-1",
            household_id="household-1",
            display_name="Kitchen",
        )
        assert space.space_id == "space-1"
        assert space.household_id == "household-1"
        assert space.display_name == "Kitchen"

    def test_multiple_spaces_can_belong_to_one_household(self) -> None:
        """R-BICEP: Boundary."""
        spaces = [
            Space(
                space_id="space-kitchen",
                household_id="household-1",
                display_name="Kitchen",
            ),
            Space(
                space_id="space-dining",
                household_id="household-1",
                display_name="Dining area",
            ),
        ]
        assert len({space.space_id for space in spaces}) == 2
        assert {space.household_id for space in spaces} == {"household-1"}

    @pytest.mark.parametrize(
        ("space_id", "household_id", "display_name"),
        [
            pytest.param("", "household-1", "Kitchen", id="empty space_id"),
            pytest.param(
                "space-1", "household/1", "Kitchen", id="invalid household_id"
            ),
            pytest.param(
                "space/1", "household-1", "Kitchen", id="invalid space_id"
            ),
            pytest.param("space-1", "household-1", " ", id="empty name"),
        ],
    )
    def test_space_creation_invalid(
        self, space_id: str, household_id: str, display_name: str
    ) -> None:
        """R-BICEP: Boundary."""
        with pytest.raises(ValidationError):
            Space(
                space_id=space_id,
                household_id=household_id,
                display_name=display_name,
            )

    def test_space_relationships_are_frozen(self) -> None:
        """R-BICEP: Error."""
        space = Space(
            space_id="space-1",
            household_id="household-1",
            display_name="Kitchen",
        )
        with pytest.raises(ValidationError):
            space.space_id = "space-2"
        with pytest.raises(ValidationError):
            space.household_id = "household-2"


class TestMember:
    """Test the Member model."""

    @pytest.mark.parametrize(
        ("member_id", "name", "email", "phone"),
        [
            pytest.param(
                "member-1",
                "John Smith",
                "jsmith@example.com",
                "555-1234",
                id="valid member",
            ),
            pytest.param(
                "member-2",
                "Jane Doe",
                None,
                None,
                id="valid member with optional fields",
            ),
        ],
    )
    def test_member_creation(
        self,
        member_id: str,
        name: str,
        email: Optional[str],
        phone: Optional[str],
    ) -> None:
        """R-BICEP: Right."""
        member = Member(
            member_id=member_id, name=name, email=email, phone=phone
        )
        assert member.member_id == member_id
        assert member.name == name
        assert member.email == email
        assert member.phone == phone

    @pytest.mark.parametrize(
        ("member_id", "name"),
        [
            pytest.param("", "John Smith", id="empty member_id"),
            pytest.param("member-1", "", id="empty name"),
            pytest.param("person/1", "John Smith", id="invalid member_id"),
            pytest.param("!", "John Smith", id="invalid member_id"),
        ],
    )
    def test_member_creation_invalid(self, member_id: str, name: str) -> None:
        """R-BICEP: Boundary."""
        with pytest.raises(ValidationError):
            Member(member_id=member_id, name=name)

    def test_member_frozen_fields(self) -> None:
        """R-BICEP: Error."""
        member = Member(
            member_id="member-1", name="John Smith", email="jsmith@eample.com"
        )
        with pytest.raises(ValidationError):
            member.member_id = "member-2"

    def test_member_optional_fields(self) -> None:
        """R-BICEP: Right."""
        member = Member(
            member_id="member-1", name="John Smith", email=None, phone=None
        )
        assert member.email is None
        assert member.phone is None


class TestMembership:
    """Test the Membership model."""

    @pytest.mark.parametrize(
        ("membership_id", "household_id", "member_id", "event"),
        [
            pytest.param(
                "membership-1",
                "household-1",
                "member-1",
                MembershipEvent.JOINED,
                id="valid membership",
            ),
            pytest.param(
                "membership-2",
                "household-1",
                "member-2",
                MembershipEvent.LEFT,
                id="valid membership",
            ),
        ],
    )
    def test_membership_creation(
        self,
        membership_id: str,
        household_id: str,
        member_id: str,
        event: MembershipEvent,
    ) -> None:
        """R-BICEP: Right."""
        membership = Membership(
            membership_id=membership_id,
            household_id=household_id,
            member_id=member_id,
            membership_event=event,
            event_date=datetime.fromisoformat("2023-01-01T00:00:00Z"),
        )
        assert membership.membership_id == membership_id
        assert membership.household_id == household_id
        assert membership.member_id == member_id
        assert membership.membership_event == event

    @pytest.mark.parametrize(
        ("event", "expected_active"),
        [
            pytest.param(
                MembershipEvent.JOINED,
                True,
                id="active membership",
            ),
            pytest.param(
                MembershipEvent.LEFT,
                False,
                id="inactive membership",
            ),
        ],
    )
    def test_membership_active_property(
        self, event: MembershipEvent, expected_active: bool
    ) -> None:
        """R-BICEP: Right."""
        membership = Membership(
            membership_id="membership-1",
            household_id="household-1",
            member_id="member-1",
            membership_event=event,
            event_date=datetime.fromisoformat("2023-01-01T00:00:00Z"),
        )
        assert membership.active == expected_active

    def test_membership_frozen_fields(self) -> None:
        """R-BICEP: Error."""
        membership = Membership(
            membership_id="membership-1",
            household_id="household-1",
            member_id="member-1",
            membership_event=MembershipEvent.JOINED,
            event_date=datetime.fromisoformat("2023-01-01T00:00:00Z"),
        )
        with pytest.raises(ValidationError):
            membership.membership_id = "membership-2"
        with pytest.raises(ValidationError):
            membership.household_id = "household-2"
        with pytest.raises(ValidationError):
            membership.member_id = "member-2"
        with pytest.raises(ValidationError):
            membership.membership_event = MembershipEvent.LEFT
        with pytest.raises(ValidationError):
            membership.event_date = datetime.fromisoformat(
                "2023-02-01T00:00:00Z"
            )
