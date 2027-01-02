"""The Scheduler application entry-point."""

from collections.abc import Iterator
from contextlib import contextmanager

from alder.logging import LogLevel, configure_logging
from alder.persistence import open_persistence
from alder.scheduler.scheduler import Scheduler
from alder.settings import AppSettings


@contextmanager
def create_app(
    *,
    settings: AppSettings | None = None,
    log_level: LogLevel = "INFO",
) -> Iterator[Scheduler]:
    """Initialise the scheduler and its persistence lifecycle.

    Args:
        settings: Application settings, or None to read the environment.
        log_level: The scheduler's log level.

    Yields:
        The scheduler configured with its persistence instance.

    """
    runtime = "scheduler"

    if settings is None:
        settings = AppSettings()

    configure_logging(
        runtime=runtime,
        service_name=settings.title.lower(),
        level=log_level,
        log_format=settings.log_format,
    )

    with open_persistence(settings.db_config) as persistence:
        yield Scheduler(settings=settings, db=persistence)
