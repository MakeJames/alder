"""Test the scheduler application factory."""

import pytest
from pytest_mock import MockerFixture

from alder.domain.household import Household
from alder.persistence import FixtureSource
from alder.scheduler.app import create_app
from alder.scheduler.scheduler import Scheduler
from alder.settings import AppSettings


def test_create_app(mocker: MockerFixture) -> None:
    """Create a configured scheduler instance."""
    configure = mocker.patch("alder.scheduler.app.configure_logging")

    settings = AppSettings(
        title="Test Alder",
        log_format="json",
    )

    with create_app(settings=settings, log_level="DEBUG") as app:
        assert isinstance(app, Scheduler)
        assert app.settings is settings

    configure.assert_called_once_with(
        runtime="scheduler",
        service_name="test alder",
        level="DEBUG",
        log_format="json",
    )


def test_scheduler_local_database(
    monkeypatch: pytest.MonkeyPatch, mocker: MockerFixture
) -> None:
    """R-BICEP: Right."""
    mocker.patch("alder.scheduler.app.configure_logging")
    monkeypatch.setenv("ALDER_DB", "memory")
    monkeypatch.setenv("ALDER_DB_FIXTURES", "local")
    with create_app() as scheduler:
        assert {row.model.name for row in scheduler.db.households.list()} == {
            "Bathhouse",
            "The Addams Family",
            "The Healer Family",
            "The Potts",
        }


def test_scheduler_restarts_with_fresh_database(mocker: MockerFixture) -> None:
    """R-BICEP: Boundary."""
    mocker.patch("alder.scheduler.app.configure_logging")
    settings = AppSettings(db_fixtures=FixtureSource.NONE)
    with create_app(settings=settings) as first:
        first.db.households.put(Household.create(name="Temporary"))
    with create_app(settings=settings) as second:
        assert second.db.households.list() == []


def test_scheduler_closes_database_on_failure(mocker: MockerFixture) -> None:
    """R-BICEP: Error."""
    configure_logging = mocker.patch("alder.scheduler.app.configure_logging")
    factory = mocker.patch("alder.scheduler.app.open_persistence")
    settings = AppSettings(db_fixtures=FixtureSource.NONE)
    db = factory.return_value.__enter__.return_value

    def evaluate() -> None:
        with create_app(settings=settings) as scheduler:
            assert scheduler.db is db
            raise RuntimeError("Evaluation failed")

    with pytest.raises(RuntimeError, match="Evaluation failed"):
        evaluate()
    factory.assert_called_once_with(settings.db_config)
    factory.return_value.__enter__.assert_called_once_with()
    factory.return_value.__exit__.assert_called_once()
    configure_logging.assert_called_once()
