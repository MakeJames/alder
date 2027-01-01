"""Test the activity module."""

from datetime import timedelta

import pytest
from pydantic import ValidationError

from alder.domain.activity import Activity, Effort, MaintenanceWindow
from tests.identifiers import sample_id


class TestMaintenanceWindow:
    """Test the MaintenanceWindow model."""

    @pytest.mark.parametrize(
        ("preferred", "outer"),
        [
            pytest.param(
                timedelta(days=1),
                timedelta(days=3),
                id="preferred less than outer",
            ),
            pytest.param(
                timedelta(days=100),
                timedelta(days=450),
                id="large time difference",
            ),
            pytest.param(
                timedelta(seconds=3000),
                timedelta(days=1),
                id="minimum time delta",
            ),
            pytest.param(
                timedelta(minutes=60),
                timedelta(days=1),
                id="time delta in minutes",
            ),
            pytest.param(
                timedelta(hours=1),
                timedelta(days=1),
                id="time delta in hours",
            ),
            pytest.param(
                timedelta(weeks=1),
                timedelta(days=10),
                id="time delta in weeks",
            ),
        ],
    )
    def test_validate_window_valid(
        self,
        preferred: timedelta,
        outer: timedelta,
    ) -> None:
        """R-BICEP: Right."""
        window = MaintenanceWindow(preferred=preferred, outer=outer)
        assert window.preferred == preferred
        assert window.outer == outer
        assert window.is_single_value is False

    @pytest.mark.parametrize(
        ("preferred", "outer"),
        [
            pytest.param(
                timedelta(days=3),
                timedelta(days=1),
                id="preferred greater than outer",
            ),
            pytest.param(
                timedelta(days=10),
                timedelta(days=5),
                id="preferred greater than outer",
            ),
            pytest.param(
                timedelta(minutes=4),
                timedelta(days=1),
                id="preferred less than minimum",
            ),
            pytest.param(
                timedelta(days=1),
                timedelta(minutes=4),
                id="outer less than minimum",
            ),
        ],
    )
    def test_validate_window_invalid(
        self,
        preferred: timedelta,
        outer: timedelta,
    ) -> None:
        """R-BICEP: Error."""
        with pytest.raises(ValidationError):
            MaintenanceWindow(preferred=preferred, outer=outer)

    @pytest.mark.parametrize(
        ("preferred", "outer"),
        [
            pytest.param(
                timedelta(days=3),
                timedelta(days=3),
                id="preferred equal to outer",
            ),
            pytest.param(
                timedelta(days=7),
                timedelta(days=7),
                id="preferred equal to outer",
            ),
            pytest.param(
                timedelta(days=1),
                None,
                id="outer is None",
            ),
        ],
    )
    def test_validate_window_equal_or_none(
        self,
        preferred: timedelta,
        outer: timedelta | None,
    ) -> None:
        """R-BICEP: Right."""
        window = MaintenanceWindow(preferred=preferred, outer=outer)
        assert window.preferred == preferred
        assert window.outer is None
        assert window.is_single_value is True

    def test_maintenance_window_immutable(self) -> None:
        """R-BICEP: Error."""
        window = MaintenanceWindow(
            preferred=timedelta(days=1),
            outer=timedelta(days=3),
        )
        with pytest.raises(ValidationError):
            window.preferred = timedelta(days=2)
        with pytest.raises(ValidationError):
            window.outer = timedelta(days=4)


class TestActivity:
    """Test the Activity model."""

    @pytest.mark.parametrize(
        ("activity_id", "household_id", "name"),
        [
            pytest.param(
                sample_id("activity-1"),
                sample_id("household-1"),
                "Peal banana",
                id="valid activity",
            ),
            pytest.param(
                sample_id("activity-2"),
                sample_id("household-2"),
                "Carve pumpkin",
                id="valid activity 2",
            ),
            pytest.param(
                sample_id("activity-3"),
                sample_id("household-3"),
                "Bake cake",
                id="valid activity 3",
            ),
            pytest.param(
                "activity-550e8400-e29b-41d4-a716-446655440000",
                "household-550e8400-e29b-41d4-a716-446655440001",
                "Wash dishes",
                id="valid activity with uuids",
            ),
        ],
    )
    def test_activity_creation(
        self,
        activity_id: str,
        household_id: str,
        name: str,
    ) -> None:
        """R-BICEP: Right."""
        activity = Activity(
            activity_id=activity_id,
            household_id=household_id,
            name=name,
        )
        assert activity.activity_id == activity_id
        assert activity.household_id == household_id
        assert activity.name == name

    @pytest.mark.parametrize(
        ("name"),
        [
            pytest.param(
                "",
                id="empty name",
            ),
            pytest.param(
                "   ",
                id="whitespace name",
            ),
            pytest.param(
                None,
                id="None name",
            ),
        ],
    )
    def test_activity_invalid_name(self, name: str | None) -> None:
        """R-BICEP: Error."""
        with pytest.raises(ValidationError):
            Activity(
                activity_id=sample_id("activity-1"),
                household_id=sample_id("household-1"),
                name=name,  # type: ignore
            )

    @pytest.mark.parametrize(
        ("description", "guidance"),
        [
            pytest.param(
                None,
                None,
                id="both None",
            ),
            pytest.param(
                "This is a description.",
                None,
                id="description only",
            ),
            pytest.param(
                None,
                "This is guidance.",
                id="guidance only",
            ),
            pytest.param(
                "This is a description.",
                "This is guidance.",
                id="both description and guidance",
            ),
        ],
    )
    def test_activity_markdown_fields(
        self,
        description: str | None,
        guidance: str | None,
    ) -> None:
        """R-BICEP: Right."""
        activity = Activity(
            activity_id=sample_id("activity-1"),
            household_id=sample_id("household-1"),
            name="Test Activity",
            description=description,
            guidance=guidance,
        )
        assert activity.description == description
        assert activity.guidance == guidance

    def test_activity_multiple_space_ids(self) -> None:
        """R-BICEP: Right."""
        space_ids = [
            sample_id("space-1"),
            sample_id("space-2"),
            sample_id("space-3"),
        ]
        activity = Activity(
            activity_id=sample_id("activity-1"),
            household_id=sample_id("household-1"),
            name="Test Activity",
            space_ids=space_ids,
        )
        assert activity.space_ids == space_ids

    @pytest.mark.parametrize(
        "estimate",
        [
            pytest.param(
                timedelta(seconds=61),
                id="minimum duration",
            ),
            pytest.param(
                timedelta(minutes=30),
                id="typical duration",
            ),
            pytest.param(
                timedelta(hours=1),
                id="long duration",
            ),
            pytest.param(
                timedelta(days=1),
                id="very long duration",
            ),
        ],
    )
    def test_activity_duration_estimate(self, estimate: timedelta) -> None:
        """R-BICEP: Right."""
        activity = Activity(
            activity_id=sample_id("activity-1"),
            household_id=sample_id("household-1"),
            name="Test Activity",
            duration=estimate,
        )
        assert activity.duration == estimate

    @pytest.mark.parametrize(
        "estimate",
        [
            pytest.param(
                timedelta(seconds=30),
                id="less than minimum duration",
            ),
            pytest.param(
                timedelta(minutes=0),
                id="zero duration",
            ),
            pytest.param(
                timedelta(minutes=-5),
                id="negative duration",
            ),
            pytest.param(
                timedelta(seconds=60),
                id="exactly minimum duration",
            ),
        ],
    )
    def test_activity_duration_invalid(self, estimate: timedelta) -> None:
        """R-BICEP: Error."""
        with pytest.raises(ValidationError):
            Activity(
                activity_id=sample_id("activity-1"),
                household_id=sample_id("household-1"),
                name="Test Activity",
                duration=estimate,
            )

    @pytest.mark.parametrize(
        ("effort_value", "expected_effort"),
        [
            pytest.param(
                Effort.LOW,
                "low",
                id="effort low",
            ),
            pytest.param(
                Effort.MODERATE,
                "moderate",
                id="effort moderate",
            ),
            pytest.param(
                Effort.HIGH,
                "high",
                id="effort high",
            ),
        ],
    )
    def test_activity_effort_mapping(
        self,
        effort_value: Effort,
        expected_effort: str,
    ) -> None:
        """R-BICEP: Right."""
        activity = Activity(
            activity_id=sample_id("activity-1"),
            household_id=sample_id("household-1"),
            name="Test Activity",
            effort=effort_value,
        )
        assert activity.effort.value == expected_effort

    @pytest.mark.parametrize(
        ("preferred", "outer"),
        [
            pytest.param(
                timedelta(days=1),
                timedelta(days=3),
                id="preferred less than outer",
            ),
            pytest.param(
                timedelta(days=7),
                None,
                id="outer is None",
            ),
        ],
    )
    def test_activity_maintenance_window(
        self,
        preferred: timedelta,
        outer: timedelta | None,
    ) -> None:
        """R-BICEP: Right."""
        window = MaintenanceWindow(preferred=preferred, outer=outer)
        activity = Activity(
            activity_id=sample_id("activity-1"),
            household_id=sample_id("household-1"),
            name="Test Activity",
            window=window,
        )
        assert activity.window is not None, "Activity.window should not be None"
        assert activity.window.preferred == preferred
        assert activity.window.outer == outer

    def test_activity_single_value_boundary(self) -> None:
        """R-BICEP: Right."""
        window = MaintenanceWindow(
            preferred=timedelta(days=3),
            outer=timedelta(days=3),
        )
        activity = Activity(
            activity_id=sample_id("activity-1"),
            household_id=sample_id("household-1"),
            name="Test Activity",
            window=window,
        )
        assert activity.window is not None, "Activity.window should not be None"
        assert activity.window.preferred == timedelta(days=3)
        assert activity.window.outer is None
        assert activity.window.is_single_value is True

    def test_activity_default_window(self) -> None:
        """R-BICEP: Right."""
        activity = Activity(
            activity_id=sample_id("activity-1"),
            household_id=sample_id("household-1"),
            name="Test Activity",
        )
        assert activity.window is not None, "Activity.window should not be None"
        assert activity.window.preferred == timedelta(days=3)
        assert activity.window.outer == timedelta(days=7)

        activity.window = None
        assert activity.window is None

    def test_activity_window_immutable(self) -> None:
        """R-BICEP: Right."""
        window = MaintenanceWindow(
            preferred=timedelta(days=1),
            outer=timedelta(days=3),
        )
        activity = Activity(
            activity_id=sample_id("activity-1"),
            household_id=sample_id("household-1"),
            name="Test Activity",
            window=window,
        )
        assert activity.window is not None, "Activity.window should not be None"

        new_window = MaintenanceWindow(
            preferred=timedelta(days=2),
            outer=timedelta(days=4),
        )
        activity.window = new_window
        assert activity.window.preferred == timedelta(days=2)
        assert activity.window.outer == timedelta(days=4)
