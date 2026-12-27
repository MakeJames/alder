"""Test the scheduler application factory."""

from pytest_mock import MockerFixture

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

    app = create_app(
        settings=settings,
        log_level="DEBUG",
    )

    assert isinstance(app, Scheduler)
    assert app.settings is settings

    configure.assert_called_once_with(
        runtime="scheduler",
        service_name="test alder",
        level="DEBUG",
        log_format="json",
    )
