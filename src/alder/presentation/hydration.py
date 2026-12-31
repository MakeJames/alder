"""Hydrate presentation models from selected domain records."""

from alder.persistence.client import DocumentClient
from alder.persistence.stores import ActivityStore, HouseholdStore, SpaceStore
from alder.presentation.models import (
    ActivitySummary,
    HomeSelection,
    HomeView,
    HouseholdSummary,
    SpaceSummary,
)


def hydrate_home(client: DocumentClient, selection: HomeSelection) -> HomeView:
    """Retrieve only the household and records selected for its home view.

    Args:
        client: The injected document client.
        selection: A selection supplied by the application for a household
            the caller may access. Duplicate activity identifiers are
            collapsed in first-occurrence order.

    Returns:
        A home view with selected activities and their referenced spaces.
        An empty activity selection returns an empty activity tuple.

    Raises:
        DocumentNotFoundError: If a required record is absent
            or belongs to another household.
        DocumentMappingError: If a stored record is invalid.
        DocumentTransportError: If communication with the provider fails.

    """
    household = HouseholdStore(client).get(selection.household_id).model
    activity_ids = tuple(dict.fromkeys(selection.activity_ids))
    activities = []
    if activity_ids:
        activities = [
            stored.model
            for stored in ActivityStore(client, household.household_id).fetch(
                activity_ids
            )
        ]
    space_ids = tuple(
        dict.fromkeys(
            space_id
            for activity in activities
            for space_id in activity.space_ids
        )
    )
    spaces = {}
    if space_ids:
        spaces = {
            stored.model.space_id: SpaceSummary(
                space_id=stored.model.space_id,
                display_name=stored.model.display_name,
            )
            for stored in SpaceStore(client, household.household_id).fetch(
                space_ids
            )
        }

    return HomeView(
        household=HouseholdSummary(
            household_id=household.household_id,
            name=household.name,
            timezone=household.tzinfo.key,
        ),
        message=selection.message,
        activities=tuple(
            ActivitySummary(
                activity_id=activity.activity_id,
                name=activity.name,
                duration=activity.duration,
                effort=activity.effort,
                spaces=tuple(
                    spaces[space_id] for space_id in activity.space_ids
                ),
            )
            for activity in activities
        ),
        context=selection.context,
    )
