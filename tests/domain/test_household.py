"""Test the household module."""

import pytest
from pydantic import ValidationError

from alder.domain.household import (
    Household,
    Space,
)
from tests.identifiers import sample_id


class TestHousehold:
    """Test the Household model."""

    @pytest.mark.parametrize(
        ("household_id", "name", "timezone"),
        [
            pytest.param(
                sample_id("household-1"),
                "Smith Family",
                "Europe/London",
                id="valid household",
            ),
            pytest.param(
                sample_id("household-2"),
                "Johnson Family",
                "America/New_York",
                id="valid household",
            ),
            pytest.param(
                sample_id("household-3"),
                "Williams Family",
                "Asia/Tokyo",
                id="valid household",
            ),
        ],
    )
    def test_household_creation(
        self, household_id: str, name: str, timezone: str
    ) -> None:
        """R-BICEP: Right."""
        household = Household(
            household_id=household_id, name=name, timezone=timezone
        )
        assert household.household_id == household_id
        assert household.name == name
        assert household.tzinfo.key == timezone

    def test_household_creation_no_timezone(self) -> None:
        """R-BICEP: Boundary."""
        household = Household(
            household_id=sample_id("household-1"),
            name="Smith Family",
        )
        assert household.household_id == sample_id("household-1")
        assert household.name == "Smith Family"
        assert household.tzinfo.key == "UTC"

    @pytest.mark.parametrize(
        ("household_id", "name", "timezone"),
        [
            pytest.param(
                "", "Smith Family", "Europe/London", id="empty household_id"
            ),
            pytest.param(
                sample_id("household-1"), "", "Europe/London", id="empty name"
            ),
            pytest.param(
                sample_id("household-1"),
                "Smith Family",
                "",
                id="empty timezone",
            ),
        ],
    )
    def test_household_creation_invalid(
        self, household_id: str, name: str, timezone: str
    ) -> None:
        """R-BICEP: Boundary."""
        with pytest.raises(ValidationError):
            Household(household_id=household_id, name=name, timezone=timezone)

    @pytest.mark.parametrize(
        ("household_id", "name", "timezone"),
        [
            pytest.param(
                sample_id("household-1"),
                "Smith Family",
                "Invalid/Timezone",
                id="invalid timezone",
            ),
        ],
    )
    def test_household_creation_invalid_timezone(
        self, household_id: str, name: str, timezone: str
    ) -> None:
        """R-BICEP: Error."""
        with pytest.raises(ValueError, match=f"Invalid timezone: {timezone}"):
            Household(household_id=household_id, name=name, timezone=timezone)

    def test_household_frozen_fields(self) -> None:
        """R-BICEP: Error."""
        household = Household(
            household_id=sample_id("household-1"),
            name="Smith Family",
            timezone="Europe/London",
        )
        with pytest.raises(ValidationError):
            household.household_id = sample_id("household-2")

    def test_household_timezone_update(self) -> None:
        """R-BICEP: Right."""
        household = Household(
            household_id=sample_id("household-1"),
            name="Smith Family",
            timezone="Europe/London",
        )
        household.timezone = "America/New_York"
        assert household.tzinfo.key == "America/New_York"

    def test_household_timezone_update_invalid(self) -> None:
        """R-BICEP: Error."""
        household = Household(
            household_id=sample_id("household-1"),
            name="Smith Family",
            timezone="Europe/London",
        )
        with pytest.raises(
            ValueError, match="Invalid timezone: Invalid/Timezone"
        ):
            household.timezone = "Invalid/Timezone"

        assert household.timezone == "Europe/London"
        assert household.tzinfo.key == "Europe/London"


class TestSpace:
    """Test the Space model."""

    def test_space_creation(self) -> None:
        """R-BICEP: Right."""
        space = Space(
            space_id=sample_id("space-1"),
            household_id=sample_id("household-1"),
            display_name="Kitchen",
        )
        assert space.space_id == sample_id("space-1")
        assert space.household_id == sample_id("household-1")
        assert space.display_name == "Kitchen"

    @pytest.mark.parametrize(
        ("space_id", "household_id", "display_name"),
        [
            pytest.param(
                "", sample_id("household-1"), "Kitchen", id="empty space_id"
            ),
            pytest.param(
                sample_id("space-1"),
                "household/1",
                "Kitchen",
                id="invalid household_id",
            ),
            pytest.param(
                "space/1",
                sample_id("household-1"),
                "Kitchen",
                id="invalid space_id",
            ),
            pytest.param(
                sample_id("space-1"),
                sample_id("household-1"),
                " ",
                id="empty name",
            ),
        ],
    )
    def test_space_creation_invalid(
        self, space_id: str, household_id: str, display_name: str
    ) -> None:
        """R-BICEP: Boundary."""
        with pytest.raises(ValidationError):
            Space(
                space_id=space_id,
                household_id=household_id,
                display_name=display_name,
            )

    def test_space_relationships_are_frozen(self) -> None:
        """R-BICEP: Error."""
        space = Space(
            space_id=sample_id("space-1"),
            household_id=sample_id("household-1"),
            display_name="Kitchen",
        )
        with pytest.raises(ValidationError):
            space.space_id = sample_id("space-2")
        with pytest.raises(ValidationError):
            space.household_id = sample_id("household-2")
