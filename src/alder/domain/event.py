"""The Event model."""

from datetime import UTC, datetime, timedelta
from enum import StrEnum

import structlog
from pydantic import (
    ConfigDict,
    Field,
    model_validator,
)

from alder.domain.identifier import IdentifierNamespace
from alder.domain.shared import (
    ActorIdentifier,
    EventIdentifier,
    HouseholdIdentifier,
    IdentifiedModel,
    MemberIdentifier,
    Name,
    OccurrenceIdentifier,
    OptionalIdentifier,
    OptionalMarkdown,
    SpaceIdentifier,
    SubjectIdentifier,
    UtcDatetime,
)

log = structlog.get_logger(__name__)


class EventType(StrEnum):
    """The type of event."""

    EVENT = "event"
    SYSTEM = "system"
    OBSERVATION = "observation"
    ACTIVITY = "activity"
    COMPLETION = "completion"
    CALENDAR = "calendar"
    CORRECTION = "correction"


class EventPressure(StrEnum):
    """The nature of an event's influence on household pressure.

    Within the household, events may introduce,
    sustain or relieve pressure.

    Four pressure models are recognised:

    - Persistent: Remains relevant until explicitly resolved.
    - Recurring: Can be relieved but accumulates again over time.
    - Ephemeral: Remains relevant within a time-bound context.
    - Opportunity: Represents a potential improvement
      without imposing an obligation to complete it.

    Resolution represents the relief of existing pressure,
    rather than a pressure model in its own right.

    """

    RESOLVED = "resolved"
    PENDING = "pending"
    RECURRING = "recurring"
    EPHEMERAL = "ephemeral"
    OPPORTUNITY = "opportunity"
    NEUTRAL = "neutral"


class Event(IdentifiedModel):
    """An event.

    Within the household, events may introduce,
    sustain or relieve pressure.
    Events are atomic,
    but can be linked to other events to form a chain of related events.
    Multiple events may be created by the same observation
    or activity, these are linked to a common occurrence.

    Events may link to an Activity or Calendar event.
    These are linked by the subject_id attribute,
    which is the identifier of the Activity or Calendar event.

    Attributes:
        event_id: The unique id of the event.
        event_type: The type of event.
        event_pressure: The influence on household pressure.
        name: The name of the event.
        description: A description of the event in Markdown format.
        household_id: The household to which the event belongs.
        space_id: The space to which the event belongs.
        subject_id: The Activity or Calendar linked to the event.
        linked_event_id: Another event to which this event is linked, if any.
        occurrence_id: The occurrence to which this event belongs, if any.
        created: When the event was created, in UTC.
        duration: The duration of the event, if known.
        created_by: The member or recognised system actor who created the event.
        member_id: The member associated with the event.
        occurred: When the event occurred, in UTC, if known.
        schema_version: The version of the recorded event representation.

    """

    _identifier_namespace = IdentifierNamespace.EVENT

    model_config = ConfigDict(
        validate_default=True,
        frozen=True,
    )

    event_id: EventIdentifier
    event_type: EventType
    event_pressure: EventPressure

    name: Name
    description: OptionalMarkdown = None

    household_id: HouseholdIdentifier
    space_id: OptionalIdentifier[SpaceIdentifier] = None

    subject_id: OptionalIdentifier[SubjectIdentifier] = None
    linked_event_id: OptionalIdentifier[EventIdentifier] = None
    occurrence_id: OptionalIdentifier[OccurrenceIdentifier] = None

    created: UtcDatetime = Field(default_factory=lambda: datetime.now(UTC))
    duration: timedelta | None = Field(
        default=None,
        gt=timedelta(0),
    )

    created_by: ActorIdentifier
    member_id: OptionalIdentifier[MemberIdentifier] = None

    occurred: UtcDatetime | None = Field(default=None)

    schema_version: int = Field(default=1, ge=1)

    @model_validator(mode="after")
    def validate_linked_event_id(self) -> "Event":
        """Validate that linked_event_id is not the same as event_id."""
        if self.linked_event_id == self.event_id:
            log.warning(
                "linked_event_id cannot be the same as event_id",
                event_id=self.event_id,
            )
            raise ValueError("linked_event_id cannot be the same as event_id")
        return self

    @model_validator(mode="after")
    def validate_correction_event(self) -> "Event":
        """Validate that correction events have a linked_event_id."""
        if (
            self.event_type == EventType.CORRECTION
            and self.linked_event_id is None
        ):
            log.warning(
                "Correction events must have a linked_event_id",
                event_id=self.event_id,
            )
            raise ValueError("correction events must have a linked_event_id")
        return self

    @property
    def effective(self) -> datetime:
        """The effective date of the event.

        If the event has an occurred date, this is used.
        Otherwise, the created date is used.

        Returns:
            The effective date of the event.

        """
        return self.occurred or self.created
