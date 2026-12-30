"""The calendar module."""

from datetime import UTC, date, datetime, time, timedelta

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from alder.domain.shared import Identifier, Name, OptionalMarkdown


class CalendarEntry(BaseModel):
    """An anticipated household occasion."""

    model_config = ConfigDict(
        validate_assignment=True,
        validate_default=True,
    )

    calendar_id: Identifier = Field(frozen=True)
    household_id: Identifier = Field(frozen=True)

    name: Name
    description: OptionalMarkdown = None

    space_ids: list[Identifier] = Field(default_factory=list)

    event_date: date
    event_time: time | None = None

    created: AwareDatetime = Field(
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
