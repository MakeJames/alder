"""Exercise home hydration against the committed domain fixtures."""

from copy import deepcopy
from datetime import datetime, timedelta
from unittest.mock import Mock, call

import pytest
from pydantic import ValidationError

from alder.persistence import Persistence
from alder.persistence.client import DocumentClient
from alder.persistence.memory import InMemoryDocumentClient
from alder.presentation.hydration import hydrate_home
from alder.presentation.models import (
    ActivitySummary,
    HomeSelection,
    HouseholdSummary,
    SpaceSummary,
)
from local_data import DATE_BASE_LINE, HOME_SELECTIONS, HOUSEHOLDS
from tests.fixtures import (
    domain_documents,
    home_selections,
    load_fixtures,
    selection_for,
)


@pytest.fixture
def client() -> DocumentClient:
    """Seed the full development document catalogue."""
    return InMemoryDocumentClient(domain_documents())


@pytest.mark.parametrize("selection", home_selections())
def test_fixture_home_selection(
    client: DocumentClient, selection: HomeSelection
) -> None:
    """R-BICEP: Cross-check."""
    fixtures = load_fixtures()
    households = {
        household.household_id: household for household in fixtures.households
    }
    expected_household = households[selection.household_id]
    activities = {
        activity.activity_id: activity
        for activity in fixtures.activities
        if activity.household_id == selection.household_id
    }
    spaces = {
        space.space_id: space
        for space in fixtures.spaces
        if space.household_id == selection.household_id
    }

    recorded_client = Mock(spec=DocumentClient, wraps=client)
    view = hydrate_home(Persistence(recorded_client), selection)

    assert view.household == HouseholdSummary(
        expected_household.household_id,
        expected_household.name,
        expected_household.tzinfo.key,
    )
    assert view.message == selection.message
    assert view.context == selection.context
    assert 0 < len(view.activities) < len(activities)
    assert view.activities == tuple(
        ActivitySummary(
            activity_id=activity.activity_id,
            name=activity.name,
            duration=activity.duration,
            effort=activity.effort,
            spaces=tuple(
                SpaceSummary(space_id, spaces[space_id].display_name)
                for space_id in activity.space_ids
            ),
        )
        for activity in (activities[key] for key in selection.activity_ids)
    )

    expected_space_ids = tuple(
        dict.fromkeys(
            space_id
            for activity_id in selection.activity_ids
            for space_id in activities[activity_id].space_ids
        )
    )
    recorded_client.get.assert_called_once_with(selection.household_id)
    assert recorded_client.fetch.call_args_list == [
        call(selection.activity_ids),
        call(expected_space_ids),
    ]
    recorded_client.query.assert_not_called()


@pytest.mark.parametrize("selection", home_selections())
def test_fixture_context_references(selection: HomeSelection) -> None:
    """R-BICEP: Cross-check."""
    fixtures = load_fixtures()
    calendar = {
        entry.calendar_id: entry
        for entry in fixtures.calendar_entries
        if entry.household_id == selection.household_id
    }
    household = next(
        model
        for model in fixtures.households
        if model.household_id == selection.household_id
    )
    baseline = datetime.fromisoformat(DATE_BASE_LINE).astimezone(
        household.tzinfo
    )
    for item in selection.context:
        assert item.reference_id in calendar
        entry = calendar[item.reference_id]
        assert item.title == entry.name
        assert entry.event_date == baseline.date() + timedelta(days=1)
        assert (
            item.description
            == f"{entry.event_date.day} {entry.event_date:%B %Y}"
        )


def test_fixture_empty_selection(client: DocumentClient) -> None:
    """R-BICEP: Boundary."""
    household_id = home_selections()[0].household_id
    recorded_client = Mock(spec=DocumentClient, wraps=client)

    view = hydrate_home(
        Persistence(recorded_client), HomeSelection(household_id)
    )

    assert view.household.household_id == household_id
    assert view.activities == ()
    assert view.message is None
    assert view.context == ()
    recorded_client.fetch.assert_not_called()
    recorded_client.query.assert_not_called()


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [
        ("activities", ["missing"], "Unknown activity"),
        ("context", [{"reference": "calendar:missing"}], "Unknown context"),
        ("household_id", "household-1", "explicit IDs"),
    ],
)
def test_invalid_home_reference(
    field: str, value: object, message: str
) -> None:
    """R-BICEP: Error."""
    definition = HOUSEHOLDS[0]
    selection = deepcopy(HOME_SELECTIONS[definition["key"]])
    selection[field] = value
    with pytest.raises(ValueError, match=message):
        selection_for(definition, selection)


def test_invalid_home_selection() -> None:
    """R-BICEP: Error."""
    definition = HOUSEHOLDS[0]
    selection = deepcopy(HOME_SELECTIONS[definition["key"]])
    selection["message"] = {"heading": "Welcome"}
    with pytest.raises(ValidationError, match="body"):
        selection_for(definition, selection)
