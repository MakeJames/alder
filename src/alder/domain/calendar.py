"""The calendar module."""

from datetime import UTC, date, datetime, time, timedelta

from pydantic import BaseModel, Field

from alder.domain.shared import Identifier, Markdown


class CalendarEntry(BaseModel):
    """An anticipated household occasion."""

    calendar_id: Identifier = Field(frozen=True)
    household_id: Identifier = Field(frozen=True)

    name: str = Field(min_length=1)
    description: Markdown | None = None

    space_ids: list[Identifier] = Field(default_factory=list)

    event_date: date
    event_time: time | None = None

    created: datetime = Field(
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
