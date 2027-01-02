"""Membership module for managing user and household membership."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from typing import Optional, Self

from pydantic import ConfigDict, EmailStr, Field

from alder.domain.identifier import IdentifierNamespace, validate_identifier
from alder.domain.shared import (
    HouseholdIdentifier,
    IdentifiedModel,
    MemberIdentifier,
    MembershipIdentifier,
    Name,
    UtcDatetime,
)
from alder.utils import as_utc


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
        """Whether this record represents a join."""
        return self.membership_event == MembershipEvent.JOINED


@dataclass(frozen=True, slots=True)
class MemberContext:
    """A member's household visibility at an evaluation time.

    Attributes:
        member_id: The internal member identifier.
        household_ids: Households with active membership at the evaluation time.
        as_of: The evaluation timestamp, in UTC.

    """

    member_id: MemberIdentifier
    household_ids: frozenset[HouseholdIdentifier]
    as_of: datetime

    @classmethod
    def from_memberships(
        cls,
        member_id: str,
        memberships: Iterable[Membership],
        *,
        at: datetime,
    ) -> Self:
        """Resolve the latest membership event for each household.

        Membership starts or ends at the event timestamp.
        Where a join and a leave share an instant, the leave takes precedence.
        A subsequent join restores visibility.

        Args:
            member_id: The internal member identifier.
            memberships: The member's membership history in any order.
            at: The inclusive evaluation timestamp, with timezone.

        Returns:
            The member's household visibility at the supplied time.

        Raises:
            ValueError: If the member identifier is invalid,
                the evaluation time lacks a timezone,
                or the history contains another member's record.

        """
        validate_identifier(member_id, IdentifierNamespace.MEMBER)
        at = as_utc(at)
        latest: dict[str, Membership] = {}
        for membership in memberships:
            if membership.member_id != member_id:
                raise ValueError("Membership belongs to another member")
            if membership.event_date > at:
                continue
            previous = latest.get(membership.household_id)
            if (
                previous is None
                or membership.event_date > previous.event_date
                or (
                    membership.event_date == previous.event_date
                    and membership.membership_event == MembershipEvent.LEFT
                )
            ):
                latest[membership.household_id] = membership

        return cls(
            member_id=member_id,
            household_ids=frozenset(
                record.household_id
                for record in latest.values()
                if record.active
            ),
            as_of=at,
        )
