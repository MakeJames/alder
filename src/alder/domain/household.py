"""The household module."""

from enum import StrEnum
from typing import Optional
from zoneinfo import ZoneInfo

import structlog
from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)

from alder.domain.shared import Identifier

log = structlog.get_logger(__name__)


class MembershipEvent(StrEnum):
    """Membership events."""

    JOINED = "membership.joined"
    LEFT = "membership.left"


class Household(BaseModel):
    """A household model.

    A "household" is one person living alone
    or a group of people (not necessarily related).
    A household lives at the same address
    and shares cooking facilities.
    They may share a living room,
    sitting room
    or dining area.

    A household can consist of a single family,
    more than one family,
    or no families (in the case of a group of unrelated people).

    A term commonly associated with families and households is "Dwelling".
    A dwelling is a self-contained unit of accommodation where
    all the rooms (including kitchen, bathroom and toilet)
    are behind a single door that only the household can use.
    A dwelling can contain one or more households.

    Attributes:
        household_id: The household ID.
        name: The household name.
        timezone: The household timezone.

    """

    household_id: Identifier = Field(frozen=True)
    name: str = Field(description="The household name.", min_length=1)
    timezone: Optional[str] = None

    @model_validator(mode="before")
    @classmethod
    def validate_timezone(cls, values: dict) -> dict:
        """Validate the timezone."""
        timezone = values.get("timezone")
        if timezone is not None:
            try:
                ZoneInfo(timezone)
            except Exception as e:
                log.error(
                    "Invalid timezone for household.",
                    household_id=values.get("household_id"),
                    timezone=timezone,
                    error=str(e),
                )
                raise ValueError(f"Invalid timezone: {timezone}") from e
        return values

    @property
    def tzinfo(self) -> ZoneInfo:
        """Return the timezone as a ZoneInfo object."""
        if self.timezone is None:
            log.warning(
                "Household timezone is None, defaulting to UTC.",
                household_id=self.household_id,
            )
            return ZoneInfo("UTC")
        return ZoneInfo(self.timezone)

    model_config = ConfigDict(
        validate_assignment=True,
        str_strip_whitespace=True,
        validate_default=True,
    )


class Member(BaseModel):
    """A household member model.

    Attributes:
        member_id: The member ID.
        name: The member name.
        email: The member email.
        phone: The member phone number.

    """

    member_id: Identifier = Field(frozen=True, min_length=1)
    name: str = Field(min_length=1)

    email: Optional[str] = None
    phone: Optional[str] = None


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
        memebership_event: The membership event.
        event_date: The date of the membership event.

    """

    membership_id: Identifier = Field(frozen=True)
    household_id: Identifier = Field(frozen=True)
    member_id: Identifier = Field(frozen=True)

    memebership_event: MembershipEvent = Field(frozen=True)
    event_date: AwareDatetime = Field(frozen=True)

    @property
    def active(self) -> bool:
        """Whether the membership remains active."""
        return self.memebership_event == MembershipEvent.JOINED
