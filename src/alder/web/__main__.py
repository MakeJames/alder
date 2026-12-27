"""Entry point for the Alder Web runtime."""

import argparse

import uvicorn

from alder.logging import logging_config
from alder.settings import AppSettings


def main() -> None:
    """Run the Alder Web runtime."""
    settings = AppSettings()
    runtime = "web"

    parser = argparse.ArgumentParser()

    host = str(settings.host)

    parser.add_argument(
        "--host",
        default=host,
        help="The host to bind the server to.",
    )

    parser.add_argument(
        "--port",
        type=int,
        default=settings.port,
        help="The port to bind the server to.",
    )

    parser.add_argument(
        "--log-level",
        default=settings.log_level,
        choices=["DEBUG", "INFO", "WARN", "ERROR", "CRITICAL"],
        help="Set the logging level.",
    )

    parser.add_argument(
        "--reload",
        action="store_true",
        help="Enable auto-reload for development.",
    )

    args = parser.parse_args()

    uvicorn.run(
        "alder.web.app:create_app",
        factory=True,
        host=args.host,
        port=args.port,
        reload=args.reload,
        log_config=logging_config(
            runtime=runtime,
            service_name=settings.title.lower(),
            level=args.log_level,
            log_format=settings.log_format,
        ),
    )


if __name__ == "__main__":
    main()
