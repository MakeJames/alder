"""The Scheduler application entry-point."""

from alder.logging import LogLevel, configure_logging
from alder.scheduler.scheduler import Scheduler
from alder.settings import AppSettings


def create_app(
    *,
    settings: AppSettings | None = None,
    log_level: LogLevel = "INFO",
) -> Scheduler:
    """Application factory for the Scheduler runtime."""
    runtime = "scheduler"

    if settings is None:
        settings = AppSettings()

    configure_logging(
        runtime=runtime,
        service_name=settings.title.lower(),
        level=log_level,
        log_format=settings.log_format,
    )

    return Scheduler(settings=settings)
