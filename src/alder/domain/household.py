"""The household module."""

from typing import Optional
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import structlog
from pydantic import (
    ConfigDict,
    Field,
    ValidationInfo,
    field_validator,
)

from alder.domain.identifier import IdentifierNamespace
from alder.domain.shared import (
    HouseholdIdentifier,
    IdentifiedModel,
    Name,
    SpaceIdentifier,
)

log = structlog.get_logger(__name__)


class Household(IdentifiedModel):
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

    _identifier_namespace = IdentifierNamespace.HOUSEHOLD

    household_id: HouseholdIdentifier = Field(frozen=True)
    name: Name
    timezone: Optional[str] = None

    @field_validator("timezone")
    @classmethod
    def validate_timezone(
        cls,
        value: str | None,
        info: ValidationInfo,
    ) -> str | None:
        """Validate the timezone."""
        if value is None:
            return value

        try:
            ZoneInfo(value)
        except (ZoneInfoNotFoundError, ValueError) as e:
            log.warning(
                "Invalid timezone provided for household",
                household_id=info.data.get("household_id", "unknown"),
            )
            raise ValueError(f"Invalid timezone: {value}") from e

        return value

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
        validate_default=True,
    )


class Space(IdentifiedModel):
    """A named area belonging to a household.

    Space relationships to activities are modeled separately so an activity
    can involve no spaces or multiple spaces.

    Attributes:
        space_id: The stable space ID.
        household_id: The owning household ID.
        display_name: The space display name.

    """

    _identifier_namespace = IdentifierNamespace.SPACE

    space_id: SpaceIdentifier = Field(frozen=True)
    household_id: HouseholdIdentifier = Field(frozen=True)
    display_name: Name

    model_config = ConfigDict(
        validate_assignment=True,
        validate_default=True,
    )
