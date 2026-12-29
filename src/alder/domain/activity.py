"""The activity module."""

from datetime import timedelta
from enum import StrEnum
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from alder.domain.shared import Identifier, Markdown


class Effort(StrEnum):
    """The amount of effort required to complete an activity."""

    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"


class MaintenanceWindow(BaseModel):
    """A period of time during which an activity can be performed.

    The maintenance window is defined by two time periods:
    - preferred: The preferred time period for performing the activity.
    - outer: The outer time period for performing the activity.

    The model validates that the preferred time period
    is less than the outer time period.

    Attributes:
        preferred: The preferred time period for performing the activity.
        outer: The outer time period for performing the activity.

    """

    preferred: timedelta = Field(
        default=timedelta(days=3),
        ge=timedelta(minutes=5),
    )
    outer: timedelta | None = Field(
        default=timedelta(days=7),
        ge=timedelta(minutes=5),
    )

    @model_validator(mode="after")
    def validate_window(self) -> Self:
        """Validate that preferred is less than outer."""
        if self.outer is None:
            return self

        if self.preferred > self.outer:
            raise ValueError(
                f"Preferred maintenance window [{self.preferred}] must be "
                f"less than outer [{self.outer}] maintenance window."
            )

        if self.preferred == self.outer:
            self.outer = None

        return self

    @property
    def is_single_value(self) -> bool:
        """Return True if the maintenance window is a single value."""
        return self.outer is None

    model_config = ConfigDict(
        validate_assignment=True,
        validate_default=True,
    )


class Activity(BaseModel):
    """A meaningful piece of work that can be measured.

    In Alder, household activities are more closely related to the outcome
    rather than a specific task.
    For example, "Reset the living room",
    "hoover the living room" is a task.
    By tracking the outcome over the task,
    the user can make better decisions about what actually needs to be done.

    Attributes:
        activity_id: The identifier for the activity.
        household_id: The identifier for the household that owns the activity.
        name: The name of the activity.
        description: A description of the activity.
        guidance: Guidance for completing the activity.
        space_ids: The identifiers for the spaces associated with the activity.
        window: The maintenance window for the activity.
        duration: The estimated duration of the activity.
        effort: The amount of effort required to complete the activity.

    """

    activity_id: Identifier = Field(frozen=True)
    household_id: Identifier = Field(frozen=True)

    name: str
    descritpion: Markdown | None = None
    guidance: Markdown | None = None
    space_ids: list[Identifier] = Field(default_factory=list)

    window: MaintenanceWindow = Field(default_factory=MaintenanceWindow)

    duration: timedelta = Field(
        default=timedelta(minutes=30),
        gt=timedelta(minutes=1),
    )
    effort: Effort = Field(default=Effort.MODERATE)

    model_config = ConfigDict(
        validate_assignment=True,
        str_strip_whitespace=True,
        validate_default=True,
    )
