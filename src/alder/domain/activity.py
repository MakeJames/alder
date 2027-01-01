"""The activity module."""

from datetime import timedelta
from enum import StrEnum

import structlog
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationInfo,
    field_validator,
)

from alder.domain.identifier import IdentifierNamespace
from alder.domain.shared import (
    ActivityIdentifier,
    HouseholdIdentifier,
    IdentifiedModel,
    Name,
    OptionalMarkdown,
    SpaceIdentifier,
)

log = structlog.get_logger(__name__)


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

    @field_validator("outer", mode="after")
    @classmethod
    def validate_outer(
        cls, value: timedelta | None, info: ValidationInfo
    ) -> timedelta | None:
        """Validate and normalise the outer interval."""
        preferred = info.data.get("preferred")

        if value is None or preferred is None:
            return value

        if value < preferred:
            log.debug(
                "Outer interval cannot be less than preferred.",
                outer=value,
                preferred=preferred,
            )
            raise ValueError("Outer interval cannot be less than preferred.")

        return None if value == preferred else value

    @property
    def is_single_value(self) -> bool:
        """Return True if the maintenance window is a single value."""
        return self.outer is None

    model_config = ConfigDict(
        validate_assignment=True,
        validate_default=True,
        frozen=True,
    )


class Activity(IdentifiedModel):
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

    _identifier_namespace = IdentifierNamespace.ACTIVITY

    activity_id: ActivityIdentifier = Field(frozen=True)
    household_id: HouseholdIdentifier = Field(frozen=True)

    name: Name
    description: OptionalMarkdown = None
    guidance: OptionalMarkdown = None
    space_ids: list[SpaceIdentifier] = Field(default_factory=list)

    window: MaintenanceWindow | None = Field(
        default_factory=lambda: MaintenanceWindow(
            preferred=timedelta(days=3),
            outer=timedelta(days=7),
        ),
    )

    duration: timedelta = Field(
        default=timedelta(minutes=30),
        gt=timedelta(minutes=1),
    )
    effort: Effort = Field(default=Effort.MODERATE)

    model_config = ConfigDict(
        validate_assignment=True,
        validate_default=True,
    )
