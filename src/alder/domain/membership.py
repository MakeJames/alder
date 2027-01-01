"""Membership module for managing user and household membership."""

from enum import StrEnum
from typing import Optional

from pydantic import ConfigDict, EmailStr, Field

from alder.domain.identifier import IdentifierNamespace
from alder.domain.shared import (
    HouseholdIdentifier,
    IdentifiedModel,
    MemberIdentifier,
    MembershipIdentifier,
    Name,
    UtcDatetime,
)


class MembershipEvent(StrEnum):
    """Membership events."""

    JOINED = "membership.joined"
    LEFT = "membership.left"


class Member(IdentifiedModel):
    """A household member model.

    Attributes:
        member_id: The member ID.
        name: The member name.
        email: The member email.
        phone: The member phone number.

    """

    _identifier_namespace = IdentifierNamespace.MEMBER

    member_id: MemberIdentifier = Field(frozen=True)
    name: Name

    email: Optional[EmailStr] = None
    phone: Optional[str] = None

    model_config = ConfigDict(
        validate_assignment=True,
        validate_default=True,
    )


class Membership(IdentifiedModel):
    """An individual's participation in a household.

    By strict definition, a person can only be a member of one household.
    In Alder, it is possible for a user to be a member of multiple households.
    The Membership model allows us to lifecycle a user's membership
    in a household over time.

    Attributes:
        membership_id: The membership ID.
        household_id: The household ID.
        member_id: The member ID.
        membership_event: The membership event.
        event_date: The timestamp of the membership event, in UTC.

    """

    _identifier_namespace = IdentifierNamespace.MEMBERSHIP

    membership_id: MembershipIdentifier
    household_id: HouseholdIdentifier
    member_id: MemberIdentifier

    membership_event: MembershipEvent
    event_date: UtcDatetime

    model_config = ConfigDict(
        frozen=True,
    )

    @property
    def active(self) -> bool:
        """Whether the membership remains active."""
        return self.membership_event == MembershipEvent.JOINED
