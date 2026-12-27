"""Entry point for the Alder scheduler runtime."""

import argparse
from collections.abc import Sequence

from alder.logging import configure_logging
from alder.scheduler.runner import run_scheduler
from alder.settings import AppSettings


def main(argv: Sequence[str] | None = None) -> None:
    """Run the Alder scheduler runtime."""
    settings = AppSettings()
    parser = argparse.ArgumentParser(prog="python -m alder.scheduler")
    parser.add_argument(
        "--once",
        action="store_true",
        help="Run one bounded idle cycle and exit.",
    )
    parser.add_argument(
        "--log-level",
        default=settings.log_level,
        choices=["DEBUG", "INFO", "WARN", "ERROR", "CRITICAL"],
        help="Set the logging level.",
    )
    args = parser.parse_args(argv)
    configure_logging(
        runtime="scheduler",
        service_name=settings.title.lower(),
        level=args.log_level,
        log_format=settings.log_format,
    )
    run_scheduler(once=args.once, configure_logging=False)


if __name__ == "__main__":
    main()
