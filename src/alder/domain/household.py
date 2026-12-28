"""The household module."""

from typing import Optional
from zoneinfo import ZoneInfo

import structlog
from pydantic import BaseModel, Field

log = structlog.get_logger(__name__)


class Address(BaseModel):
    """An address.

    Addresses are used to identify a location.
    Globally, addresses can be very different in format and content.

    Attributes:
        address_id: The address ID.
        line_1: The street address.
        line_2: Line 2 of the address.
        line_3: Line 3 of the address.
        postal_code: The postal code.
        city_name: The city name.
        county: The county, state or district.

    """

    address_id: str = Field(
        description="The address ID.",
        frozen=True,
        pattern=r"^[a-zA-Z0-9_-]+$",
    )
    line_1: str = Field(description="The street address.", min_length=1)
    line_2: Optional[str] = Field(None, description="Line 2 of the address.")
    line_3: Optional[str] = Field(None, description="Line 3 of the address.")
    postal_code: Optional[str] = Field(None, description="The postal code.")
    city_name: Optional[str] = Field(None, description="The city name.")
    county: Optional[str] = Field(None, description="The county.")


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
        addresses: The household addresses.

    """

    household_id: str = Field(
        description="The household ID.",
        frozen=True,
        pattern=r"^[a-zA-Z0-9_-]+$",
    )
    name: str = Field(description="The household name.", min_length=1)
    timezone: ZoneInfo = Field(description="The household timezone.")

    addresses: list[Address] = Field(
        [],
        description="The household addresses.",
    )


class Member(BaseModel):
    """A household member model.

    Attributes:
        member_id: The member ID.
        name: The member name.
        email: The member email.
        phone: The member phone number.

    """

    member_id: str = Field(
        description="The member ID.",
        frozen=True,
        pattern=r"^[a-zA-Z0-9_-]+$",
    )
    name: str = Field(
        description="The member name.",
        min_length=1,
    )

    email: Optional[str] = Field(None, description="The member email.")
    phone: Optional[str] = Field(None, description="The member phone number.")


class HouseholdMembers(BaseModel):
    """A household members model.

    A lookup model for household memebers.
    References a household ID and the member IDs
    that belong to that household.

    Attributes:
        household_id: The household ID.
        members: The household members.

    """

    household_id: str = Field(
        description="The household ID.",
        frozen=True,
        pattern=r"^[a-zA-Z0-9_-]+$",
    )
    members: list[str] = Field(
        description="The household members.",
        min_length=1,
    )


class MemberHouseholds(BaseModel):
    """A member households model.

    A lookup model for households that a member belongs to.
    By strict definition, people can only belong to one household.
    However, in practice, people can belong to multiple households.
    This model allows for that flexibility.

    References the member ID and the household IDs
    that the member belongs to.

    Attributes:
        member_id: The member ID.
        households: The member households.

    """

    member_id: str = Field(
        description="The member ID.",
        frozen=True,
        pattern=r"^[a-zA-Z0-9_-]+$",
    )
    households: list[str] = Field(
        description="The member households.",
    )
