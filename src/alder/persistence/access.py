"""Typed access to the domain stores belonging to one document client."""

from dataclasses import dataclass

from alder.domain.household import Household
from alder.domain.identifier import IdentifierNamespace, validate_identifier
from alder.persistence.client import DocumentClient
from alder.persistence.errors import DocumentNotFoundError
from alder.persistence.journal import EventJournal
from alder.persistence.stores import (
    ActivityStore,
    CalendarStore,
    HouseholdStore,
    MembershipStore,
    MemberStore,
    SpaceStore,
    Stored,
)


@dataclass(frozen=True, slots=True)
class HouseholdPersistence:
    """Domain stores scoped to a single household.

    Attributes:
        household: The household and its revision at construction.
        spaces: The household's spaces.
        activities: The household's activities.
        calendar: The household's calendar.
        memberships: The household's membership records.
        events: The household's event journal.

    """

    household: Stored[Household]
    spaces: SpaceStore
    activities: ActivityStore
    calendar: CalendarStore
    memberships: MembershipStore
    events: EventJournal


class Persistence:
    """Application entry point for a single document client.

    Attributes:
        households: Household discovery and storage.
        members: Member storage and membership visibility.

    """

    def __init__(self, client: DocumentClient) -> None:
        """Initialise access using the supplied document client.

        Args:
            client: The shared client for the lifetime of the runtime.

        """
        self._client = client
        self.households = HouseholdStore(client)
        self.members = MemberStore(client)

    def household(self, household_id: str) -> HouseholdPersistence:
        """Retrieve a household and its scoped stores.

        Callers establish the actor's access before selecting a household.
        Related records are retrieved through the selected stores.

        Args:
            household_id: The selected household identifier.

        Returns:
            The household and its scoped stores.

        Raises:
            ValueError: If the household identifier is invalid.
            DocumentNotFoundError: If the household is absent.
            DocumentMappingError: If the stored household is invalid.
            DocumentTransportError: If communication with the provider fails.

        """
        validate_identifier(household_id, IdentifierNamespace.HOUSEHOLD)
        household = self.households.get(household_id)
        if household.model.household_id != household_id:
            raise DocumentNotFoundError(household_id)
        return HouseholdPersistence(
            household=household,
            spaces=SpaceStore(self._client, household_id),
            activities=ActivityStore(self._client, household_id),
            calendar=CalendarStore(self._client, household_id),
            memberships=MembershipStore(self._client, household_id),
            events=EventJournal(self._client, household_id),
        )
