"""Entry point for the Alder scheduler runtime."""

import argparse
import asyncio
import signal

from alder.logging import LogLevel
from alder.scheduler.app import create_app
from alder.settings import AppSettings


async def serve(
    settings: AppSettings,
    log_level: LogLevel,
    once: bool,
) -> None:
    """Run the configured scheduler."""
    with create_app(settings=settings, log_level=log_level) as app:
        if once:
            await app.run_once()
            return

        loop = asyncio.get_running_loop()

        for sig in (signal.SIGTERM, signal.SIGINT):
            loop.add_signal_handler(sig, app.stop)

        try:
            await app.run()
        finally:
            for sig in (signal.SIGTERM, signal.SIGINT):
                loop.remove_signal_handler(sig)


def main() -> None:
    """Initialise the scheduler runtime."""
    settings = AppSettings()

    parser = argparse.ArgumentParser(description="Run the Alder scheduler.")

    parser.add_argument(
        "--once",
        action="store_true",
        help="Run a single evaluation cycle.",
    )

    parser.add_argument(
        "--log-level",
        default=settings.log_level,
        choices=["DEBUG", "INFO", "WARN", "ERROR", "CRITICAL"],
        help="Set the logging level.",
    )

    args = parser.parse_args()

    asyncio.run(
        serve(
            settings=settings,
            log_level=args.log_level,
            once=args.once,
        )
    )


if __name__ == "__main__":
    main()
