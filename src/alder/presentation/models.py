"""Typed read models for a household home view."""

from dataclasses import dataclass
from datetime import timedelta

from alder.domain.activity import Effort


@dataclass(frozen=True, slots=True)
class HomeMessage:
    """The message selected for the household home view.

    Attributes:
        heading: A short message heading.
        body: The accompanying message text.

    """

    heading: str
    body: str


@dataclass(frozen=True, slots=True)
class ContextItem:
    """A relevant piece of household context.

    Attributes:
        title: A short label.
        description: Why the item is relevant.
        reference_id: The domain object associated with the item, if any.

    """

    title: str
    description: str
    reference_id: str | None = None


@dataclass(frozen=True, slots=True)
class HouseholdSummary:
    """The household's display context.

    Attributes:
        household_id: The household identifier.
        name: The household name.
        timezone: The household's effective timezone.

    """

    household_id: str
    name: str
    timezone: str


@dataclass(frozen=True, slots=True)
class SpaceSummary:
    """A space referenced by a selected activity.

    Attributes:
        space_id: The space identifier.
        display_name: The space name.

    """

    space_id: str
    display_name: str


@dataclass(frozen=True, slots=True)
class ActivitySummary:
    """The information needed to present a selected activity.

    Attributes:
        activity_id: The activity identifier.
        name: The activity name.
        duration: The estimated duration.
        effort: The estimated effort.
        spaces: The spaces associated with the activity, in reference order.

    """

    activity_id: str
    name: str
    duration: timedelta
    effort: Effort
    spaces: tuple[SpaceSummary, ...] = ()


@dataclass(frozen=True, slots=True)
class HomeSelection:
    """Select the context and activity identifiers for a home view.

    Attributes:
        household_id: The household whose view is requested.
        activity_ids: Selected activity identifiers in presentation order.
        message: The selected household message, if available.
        context: The selected contextual items.

    """

    household_id: str
    activity_ids: tuple[str, ...] = ()
    message: HomeMessage | None = None
    context: tuple[ContextItem, ...] = ()


@dataclass(frozen=True, slots=True)
class HomeView:
    """The hydrated information needed for a household home view.

    Attributes:
        household: The household display context.
        activities: The selected activity summaries in presentation order.
        message: The selected household message, if available.
        context: The selected contextual items.

    """

    household: HouseholdSummary
    activities: tuple[ActivitySummary, ...] = ()
    message: HomeMessage | None = None
    context: tuple[ContextItem, ...] = ()
