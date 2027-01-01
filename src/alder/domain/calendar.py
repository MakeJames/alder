"""The calendar module."""

from datetime import UTC, date, datetime, time, timedelta

from pydantic import ConfigDict, Field

from alder.domain.identifier import IdentifierNamespace
from alder.domain.shared import (
    CalendarIdentifier,
    HouseholdIdentifier,
    IdentifiedModel,
    Name,
    OptionalMarkdown,
    SpaceIdentifier,
    UtcDatetime,
)


class CalendarEntry(IdentifiedModel):
    """An anticipated household occasion."""

    _identifier_namespace = IdentifierNamespace.CALENDAR

    model_config = ConfigDict(
        validate_assignment=True,
        validate_default=True,
    )

    calendar_id: CalendarIdentifier = Field(frozen=True)
    household_id: HouseholdIdentifier = Field(frozen=True)

    name: Name
    description: OptionalMarkdown = None

    space_ids: list[SpaceIdentifier] = Field(default_factory=list)

    event_date: date
    event_time: time | None = None

    created: UtcDatetime = Field(
        default_factory=lambda: datetime.now(UTC), frozen=True
    )

    duration: timedelta = Field(gt=timedelta(0))

    preparation_window: timedelta | None = Field(
        default=None,
        ge=timedelta(0),
    )

    recovery_window: timedelta | None = Field(
        default=None,
        ge=timedelta(0),
    )
