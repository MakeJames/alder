"""Entry point for the Alder scheduler runtime."""

import argparse
from collections.abc import Sequence

from alder.scheduler.runner import run_scheduler


def main(argv: Sequence[str] | None = None) -> None:
    """Run the Alder scheduler runtime."""
    parser = argparse.ArgumentParser(prog="python -m alder.scheduler")
    parser.add_argument(
        "--once",
        action="store_true",
        help="Run one bounded idle cycle and exit.",
    )
    args = parser.parse_args(argv)
    run_scheduler(once=args.once)


if __name__ == "__main__":
    main()
