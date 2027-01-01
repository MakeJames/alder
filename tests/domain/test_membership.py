"""Test the Membership module."""

from datetime import UTC, datetime
from typing import Optional

import pytest
from pydantic import ValidationError

from alder.domain.membership import (
    Member,
    Membership,
    MembershipEvent,
)
from tests.identifiers import sample_id


class TestMember:
    """Test the Member model."""

    @pytest.mark.parametrize(
        ("member_id", "name", "email", "phone"),
        [
            pytest.param(
                sample_id("member-1"),
                "John Smith",
                "jsmith@example.com",
                "555-1234",
                id="valid member",
            ),
            pytest.param(
                sample_id("member-2"),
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
            pytest.param(sample_id("member-1"), "", id="empty name"),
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
            member_id=sample_id("member-1"),
            name="John Smith",
            email="jsmith@eample.com",
        )
        with pytest.raises(ValidationError):
            member.member_id = sample_id("member-2")

    def test_member_optional_fields(self) -> None:
        """R-BICEP: Right."""
        member = Member(
            member_id=sample_id("member-1"),
            name="John Smith",
            email=None,
            phone=None,
        )
        assert member.email is None
        assert member.phone is None


class TestMembership:
    """Test the Membership model."""

    @pytest.mark.parametrize(
        ("membership_id", "household_id", "member_id", "event"),
        [
            pytest.param(
                sample_id("membership-1"),
                sample_id("household-1"),
                sample_id("member-1"),
                MembershipEvent.JOINED,
                id="valid membership",
            ),
            pytest.param(
                sample_id("membership-2"),
                sample_id("household-1"),
                sample_id("member-2"),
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
            membership_id=sample_id("membership-1"),
            household_id=sample_id("household-1"),
            member_id=sample_id("member-1"),
            membership_event=event,
            event_date=datetime.fromisoformat("2023-01-01T00:00:00Z"),
        )
        assert membership.active == expected_active

    def test_membership_frozen_fields(self) -> None:
        """R-BICEP: Error."""
        membership = Membership(
            membership_id=sample_id("membership-1"),
            household_id=sample_id("household-1"),
            member_id=sample_id("member-1"),
            membership_event=MembershipEvent.JOINED,
            event_date=datetime.fromisoformat("2023-01-01T00:00:00Z"),
        )
        with pytest.raises(ValidationError):
            membership.membership_id = sample_id("membership-2")
        with pytest.raises(ValidationError):
            membership.household_id = sample_id("household-2")
        with pytest.raises(ValidationError):
            membership.member_id = sample_id("member-2")
        with pytest.raises(ValidationError):
            membership.membership_event = MembershipEvent.LEFT
        with pytest.raises(ValidationError):
            membership.event_date = datetime.fromisoformat(
                "2023-02-01T00:00:00Z"
            )


def test_membership_timestamp_normalised() -> None:
    """R-BICEP: Right."""
    membership = Membership(
        membership_id=sample_id("membership-1"),
        household_id=sample_id("household-1"),
        member_id=sample_id("member-1"),
        membership_event=MembershipEvent.JOINED,
        event_date=datetime.fromisoformat("2023-01-01T00:30:00+02:00"),
    )
    assert membership.event_date == datetime(2022, 12, 31, 22, 30, tzinfo=UTC)
    assert membership.event_date.tzinfo is UTC
