"""Membership module for managing user and household membership."""

from datetime import UTC, datetime
from enum import StrEnum
from typing import Optional

import structlog
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from alder.domain.shared import Identifier, Name

log = structlog.get_logger(__name__)


class MembershipEvent(StrEnum):
    """Membership events."""

    JOINED = "membership.joined"
    LEFT = "membership.left"


class Member(BaseModel):
    """A household member model.

    Attributes:
        member_id: The member ID.
        name: The member name.
        email: The member email.
        phone: The member phone number.

    """

    member_id: Identifier = Field(frozen=True)
    name: Name

    email: Optional[str] = None
    phone: Optional[str] = None

    model_config = ConfigDict(
        validate_assignment=True,
        str_strip_whitespace=True,
        validate_default=True,
    )


class Membership(BaseModel):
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
        event_date: The date of the membership event.

    """

    membership_id: Identifier
    household_id: Identifier
    member_id: Identifier

    membership_event: MembershipEvent
    event_date: AwareDatetime = Field(
        default_factory=lambda: datetime.now(UTC),
    )

    model_config = ConfigDict(
        frozen=True,
    )

    @property
    def active(self) -> bool:
        """Whether the membership remains active."""
        return self.membership_event == MembershipEvent.JOINED
