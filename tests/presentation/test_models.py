"""Test household presentation models."""

from dataclasses import FrozenInstanceError
from datetime import timedelta

import pytest

from alder.domain.activity import Effort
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


def test_empty_home_selection() -> None:
    """R-BICEP: Boundary."""
    selection = HomeSelection(household_id=sample_id("household-1"))
    assert selection.activity_ids == ()
    assert selection.message is None
    assert selection.context == ()


def test_empty_home_view() -> None:
    """R-BICEP: Boundary."""
    view = HomeView(
        household=HouseholdSummary(sample_id("household-1"), "Home", "UTC")
    )
    assert view.activities == ()
    assert view.message is None
    assert view.context == ()


def test_activity_summary_preserves_capacity_dimensions() -> None:
    """R-BICEP: Right."""
    summary = ActivitySummary(
        activity_id=sample_id("activity-1"),
        name="Reset kitchen",
        duration=timedelta(minutes=12, seconds=30),
        effort=Effort.HIGH,
        spaces=(SpaceSummary(sample_id("space-1"), "Kitchen"),),
    )
    assert summary.duration == timedelta(minutes=12, seconds=30)
    assert summary.effort is Effort.HIGH
    assert summary.spaces == (SpaceSummary(sample_id("space-1"), "Kitchen"),)


def test_home_view_accepts_selected_context() -> None:
    """R-BICEP: Right."""
    message = HomeMessage("Welcome home", "Choose something that suits you.")
    context = ContextItem(
        "Visitors", "Friends are visiting.", sample_id("calendar-1")
    )
    view = HomeView(
        household=HouseholdSummary(sample_id("household-1"), "Home", "UTC"),
        message=message,
        context=(context,),
    )
    assert view.message == message
    assert view.context == (context,)


def test_home_view_is_frozen() -> None:
    """R-BICEP: Error."""
    view = HomeView(
        household=HouseholdSummary(sample_id("household-1"), "Home", "UTC")
    )
    with pytest.raises(FrozenInstanceError):
        view.message = HomeMessage("Changed", "Changed")  # type: ignore[misc]
