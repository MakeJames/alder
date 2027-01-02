"""Test the home view hydration boundary."""

from datetime import timedelta
from unittest.mock import Mock, call

import pytest

from alder.domain.activity import Activity, Effort
from alder.domain.household import Household, Space
from alder.domain.membership import Member
from alder.persistence import Persistence
from alder.persistence.client import DocumentClient
from alder.persistence.document import Document
from alder.persistence.errors import (
    DocumentNotFoundError,
    DocumentTransportError,
)
from alder.persistence.mapping import (
    ACTIVITY_MAPPER,
    HOUSEHOLD_MAPPER,
    MEMBER_MAPPER,
    SPACE_MAPPER,
    DocumentMappingError,
)
from alder.persistence.memory import InMemoryDocumentClient
from alder.presentation.hydration import hydrate_home
from alder.presentation.models import (
    ActivitySummary,
    ContextItem,
    HomeMessage,
    HomeSelection,
    HomeView,
    HouseholdSummary,
    SpaceSummary,
)
from tests.identifiers import sample_id


@pytest.fixture
def client() -> DocumentClient:
    """Seed independent household, space, activity and member documents."""
    return InMemoryDocumentClient(
        [
            HOUSEHOLD_MAPPER.to_document(
                Household(
                    household_id=sample_id("household-1"),
                    name="Home",
                    timezone="Europe/London",
                )
            ),
            HOUSEHOLD_MAPPER.to_document(
                Household(
                    household_id=sample_id("household-2"),
                    name="Other household",
                )
            ),
            MEMBER_MAPPER.to_document(
                Member(member_id=sample_id("member-1"), name="Member")
            ),
            SPACE_MAPPER.to_document(
                Space(
                    space_id=sample_id("space-1"),
                    household_id=sample_id("household-1"),
                    display_name="Kitchen",
                )
            ),
            SPACE_MAPPER.to_document(
                Space(
                    space_id=sample_id("space-2"),
                    household_id=sample_id("household-1"),
                    display_name="Hall",
                )
            ),
            SPACE_MAPPER.to_document(
                Space(
                    space_id=sample_id("space-3"),
                    household_id=sample_id("household-1"),
                    display_name="Bedroom",
                )
            ),
            SPACE_MAPPER.to_document(
                Space(
                    space_id=sample_id("space-4"),
                    household_id=sample_id("household-2"),
                    display_name="Other kitchen",
                )
            ),
            ACTIVITY_MAPPER.to_document(
                Activity(
                    activity_id=sample_id("activity-1"),
                    household_id=sample_id("household-1"),
                    name="Reset kitchen",
                    space_ids=[sample_id("space-1"), sample_id("space-2")],
                    duration=timedelta(minutes=25),
                    effort=Effort.MODERATE,
                    description="Activity detail text.",
                )
            ),
            ACTIVITY_MAPPER.to_document(
                Activity(
                    activity_id=sample_id("activity-2"),
                    household_id=sample_id("household-1"),
                    name="Clear hall",
                    space_ids=[sample_id("space-2")],
                    duration=timedelta(minutes=10),
                    effort=Effort.LOW,
                )
            ),
            ACTIVITY_MAPPER.to_document(
                Activity(
                    activity_id=sample_id("activity-3"),
                    household_id=sample_id("household-1"),
                    name="Unselected",
                    space_ids=[sample_id("space-3")],
                )
            ),
            ACTIVITY_MAPPER.to_document(
                Activity(
                    activity_id=sample_id("activity-4"),
                    household_id=sample_id("household-2"),
                    name="Other activity",
                    space_ids=[sample_id("space-4")],
                )
            ),
            ACTIVITY_MAPPER.to_document(
                Activity(
                    activity_id=sample_id("activity-5"),
                    household_id=sample_id("household-1"),
                    name="Review supplies",
                )
            ),
        ]
    )


def test_hydrate_home(client: DocumentClient) -> None:
    """R-BICEP: Right."""
    message = HomeMessage("Welcome home", "Choose something that suits you.")
    context = ContextItem(
        "Visitors", "Friends are visiting.", sample_id("calendar-1")
    )
    selection = HomeSelection(
        household_id=sample_id("household-1"),
        activity_ids=(sample_id("activity-2"), sample_id("activity-1")),
        message=message,
        context=(context,),
    )
    assert hydrate_home(Persistence(client), selection) == HomeView(
        household=HouseholdSummary(
            sample_id("household-1"), "Home", "Europe/London"
        ),
        message=message,
        context=(context,),
        activities=(
            ActivitySummary(
                activity_id=sample_id("activity-2"),
                name="Clear hall",
                duration=timedelta(minutes=10),
                effort=Effort.LOW,
                spaces=(SpaceSummary(sample_id("space-2"), "Hall"),),
            ),
            ActivitySummary(
                activity_id=sample_id("activity-1"),
                name="Reset kitchen",
                duration=timedelta(minutes=25),
                effort=Effort.MODERATE,
                spaces=(
                    SpaceSummary(sample_id("space-1"), "Kitchen"),
                    SpaceSummary(sample_id("space-2"), "Hall"),
                ),
            ),
        ),
    )


def test_reads_only_selected_records(client: DocumentClient) -> None:
    """R-BICEP: Cross-check."""
    recorded_client = Mock(spec=DocumentClient, wraps=client)
    view = hydrate_home(
        Persistence(recorded_client),
        HomeSelection(
            household_id=sample_id("household-1"),
            activity_ids=(
                sample_id("activity-2"),
                sample_id("activity-1"),
                sample_id("activity-2"),
            ),
            context=(
                ContextItem("Visitors", "Coming soon", sample_id("calendar-1")),
            ),
        ),
    )
    assert tuple(activity.activity_id for activity in view.activities) == (
        sample_id("activity-2"),
        sample_id("activity-1"),
    )
    recorded_client.get.assert_called_once_with(sample_id("household-1"))
    assert recorded_client.fetch.call_args_list == [
        call((sample_id("activity-2"), sample_id("activity-1"))),
        call((sample_id("space-2"), sample_id("space-1"))),
    ]
    recorded_client.query.assert_not_called()
    recorded_client.check.assert_not_called()
    recorded_client.put.assert_not_called()


def test_empty_selection(client: DocumentClient) -> None:
    """R-BICEP: Boundary."""
    recorded_client = Mock(spec=DocumentClient, wraps=client)
    view = hydrate_home(
        Persistence(recorded_client),
        HomeSelection(household_id=sample_id("household-1")),
    )
    assert view == HomeView(
        household=HouseholdSummary(
            sample_id("household-1"), "Home", "Europe/London"
        ),
    )
    recorded_client.get.assert_called_once_with(sample_id("household-1"))
    recorded_client.fetch.assert_not_called()
    recorded_client.query.assert_not_called()


def test_activity_without_space(client: DocumentClient) -> None:
    """R-BICEP: Boundary."""
    recorded_client = Mock(spec=DocumentClient, wraps=client)
    view = hydrate_home(
        Persistence(recorded_client),
        HomeSelection(
            household_id=sample_id("household-1"),
            activity_ids=(sample_id("activity-5"),),
        ),
    )
    assert view.activities[0].spaces == ()
    recorded_client.fetch.assert_called_once_with((sample_id("activity-5"),))


def test_household_default_timezone(client: DocumentClient) -> None:
    """R-BICEP: Boundary."""
    view = hydrate_home(
        Persistence(client),
        HomeSelection(household_id=sample_id("household-2")),
    )
    assert view.household.timezone == "UTC"


def test_missing_household(client: DocumentClient) -> None:
    """R-BICEP: Error."""
    with pytest.raises(DocumentNotFoundError) as error:
        hydrate_home(
            Persistence(client),
            HomeSelection(household_id=sample_id("household-missing")),
        )
    assert error.value.document_id == sample_id("household-missing")


def test_missing_activity(client: DocumentClient) -> None:
    """R-BICEP: Error."""
    with pytest.raises(DocumentNotFoundError) as error:
        hydrate_home(
            Persistence(client),
            HomeSelection(
                household_id=sample_id("household-1"),
                activity_ids=(sample_id("activity-missing"),),
            ),
        )
    assert error.value.document_id == sample_id("activity-missing")


def test_other_household_activity(client: DocumentClient) -> None:
    """R-BICEP: Error."""
    with pytest.raises(DocumentNotFoundError) as error:
        hydrate_home(
            Persistence(client),
            HomeSelection(
                household_id=sample_id("household-1"),
                activity_ids=(sample_id("activity-4"),),
            ),
        )
    assert error.value.document_id == sample_id("activity-4")


def test_missing_space_reference(client: DocumentClient) -> None:
    """R-BICEP: Error."""
    client.put(
        ACTIVITY_MAPPER.to_document(
            Activity(
                activity_id=sample_id("activity-missing-space"),
                household_id=sample_id("household-1"),
                name="Missing space",
                space_ids=[sample_id("space-missing")],
            )
        )
    )
    with pytest.raises(DocumentNotFoundError) as error:
        hydrate_home(
            Persistence(client),
            HomeSelection(
                household_id=sample_id("household-1"),
                activity_ids=(sample_id("activity-missing-space"),),
            ),
        )
    assert error.value.document_id == sample_id("space-missing")


def test_other_household_space_reference(client: DocumentClient) -> None:
    """R-BICEP: Error."""
    client.put(
        ACTIVITY_MAPPER.to_document(
            Activity(
                activity_id=sample_id("activity-other-space"),
                household_id=sample_id("household-1"),
                name="Other space",
                space_ids=[sample_id("space-4")],
            )
        )
    )
    with pytest.raises(DocumentNotFoundError) as error:
        hydrate_home(
            Persistence(client),
            HomeSelection(
                household_id=sample_id("household-1"),
                activity_ids=(sample_id("activity-other-space"),),
            ),
        )
    assert error.value.document_id == sample_id("space-4")


def test_invalid_stored_activity(client: DocumentClient) -> None:
    """R-BICEP: Error."""
    client.put(
        Document(
            sample_id("activity-invalid"),
            {
                "type": "activity",
                "schema_version": 2,
                "household_id": sample_id("household-1"),
            },
        )
    )
    with pytest.raises(
        DocumentMappingError, match="unsupported schema version"
    ):
        hydrate_home(
            Persistence(client),
            HomeSelection(
                household_id=sample_id("household-1"),
                activity_ids=(sample_id("activity-invalid"),),
            ),
        )


def test_provider_unavailable() -> None:
    """R-BICEP: Error."""
    client = Mock(spec=DocumentClient)
    client.get.side_effect = DocumentTransportError("Unavailable")
    with pytest.raises(DocumentTransportError, match="Unavailable"):
        hydrate_home(
            Persistence(client),
            HomeSelection(household_id=sample_id("household-1")),
        )
