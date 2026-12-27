"""Run the Alder scheduler runtime."""

import logging
import signal
from threading import Event
from types import FrameType

from alder.logging import configure_logging as configure_runtime_logging
from alder.settings import AppSettings


def run_scheduler(
    *, once: bool = False, configure_logging: bool = True
) -> None:
    """Start the idle scheduler runtime."""
    if configure_logging:
        settings = AppSettings()
        configure_runtime_logging(
            runtime="scheduler",
            service_name=settings.title.lower(),
            level=settings.log_level,
            log_format=settings.log_format,
        )

    logger = logging.getLogger(__name__)
    stop_event = Event()
    previous_handlers: dict[signal.Signals, signal.Handlers] = {}

    def request_stop(_signum: int, _frame: FrameType | None) -> None:
        """Request a graceful scheduler shutdown."""
        stop_event.set()

    logger.info("scheduler_started")
    try:
        if not once:
            for signum in (signal.SIGINT, signal.SIGTERM):
                previous_handlers[signum] = signal.signal(signum, request_stop)

        logger.info("evaluation_not_configured")
        if not once:
            stop_event.wait()
    finally:
        for signum, handler in previous_handlers.items():
            signal.signal(signum, handler)
        logger.info("scheduler_stopped")
