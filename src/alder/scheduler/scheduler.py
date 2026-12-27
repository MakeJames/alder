"""The Alder Scheduler runtime."""

import asyncio

import structlog

from alder.settings import AppSettings

log = structlog.get_logger(__name__)


class Scheduler:
    """Manage the Alder Scheduler runtime lifecycle.

    Args:
        settings (AppSettings): The application settings.

    Methods:
        run_once: Execute a single evaluation cycle.
        run: Run the Scheduler runtime.
        stop: Request graceful scheduler shutdown.

    """

    def __init__(self, settings: AppSettings) -> None:
        """Initialize the Scheduler runtime."""
        log.info("Starting Alder Scheduler runtime.")
        self.settings = settings
        self._stop_event = asyncio.Event()

    async def run_once(self) -> None:
        """Execute a single evaluation cycle."""
        log.info("scheduler.no_work_configured")

    async def run(self) -> None:
        """Run the Scheduler runtime."""
        log.info("scheduler.started")

        try:
            await self._stop_event.wait()
        finally:
            log.info("scheduler.stopped")

    def stop(self) -> None:
        """Request graceful scheduler shutdown."""
        self._stop_event.set()
