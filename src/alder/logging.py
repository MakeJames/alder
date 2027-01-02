"""Shared logging utilities for the application."""

import os
import sys
from logging.config import dictConfig
from typing import Literal

import click
import structlog
from structlog.dev import (
    Column,
    ConsoleRenderer,
    plain_traceback,
)
from structlog.stdlib import ProcessorFormatter
from structlog.typing import EventDict, Processor, WrappedLogger

type LogFormat = Literal["text", "json"]

type LogLevel = Literal[
    "DEBUG",
    "INFO",
    "WARN",
    "ERROR",
    "CRITICAL",
]


def make_console_renderer() -> ConsoleRenderer:
    """Construct the console renderer."""
    colors = sys.stdout.isatty() and "NO_COLOR" not in os.environ

    runtime_colors = {
        "web": "cyan",
        "scheduler": "magenta",
    }

    def format_runtime(key: str, value: object) -> str:
        """Format the runtime identifier."""
        label = f"[{value!s:^9}]"

        if not colors:
            return label

        return click.style(
            label,
            fg=runtime_colors.get(str(value)),
            bold=True,
        )

    renderer = ConsoleRenderer(
        colors=colors,
        exception_formatter=plain_traceback,
    )

    renderer.columns = [
        Column("runtime", format_runtime),
        *renderer.columns,
    ]

    return renderer


def make_formatter(
    service_name: str,
    runtime: str,
    log_format: LogFormat = "text",
) -> ProcessorFormatter:
    """Create a structlog ProcessorFormatter.

    Args:
        service_name: The name of the service (e.g., "alder").
        runtime: The runtime environment (e.g., "web").
        log_format: The desired log format ("text" or "json").

    Returns:
        A configured ProcessorFormatter instance.

    """

    def add_runtime_context(
        logger: WrappedLogger,
        method: str,
        event: EventDict,
    ) -> EventDict:
        """Add runtime context to the log event."""
        event["service"] = service_name
        event["runtime"] = runtime
        return event

    shared_processors: list[Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(
            fmt="iso",
            utc=True,
        ),
        add_runtime_context,
    ]

    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.StackInfoRenderer(),
            *shared_processors,
            ProcessorFormatter.wrap_for_formatter,
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=False,
    )

    processors: list[Processor] = [
        ProcessorFormatter.remove_processors_meta,
    ]

    if log_format == "json":
        processors.extend(
            [
                structlog.processors.format_exc_info,
                structlog.processors.JSONRenderer(),
            ]
        )
    else:
        processors.append(make_console_renderer())

    return ProcessorFormatter(
        foreign_pre_chain=shared_processors,
        processors=processors,
    )


def logging_config(
    *,
    runtime: str,
    service_name: str = "alder",
    level: LogLevel = "INFO",
    log_format: LogFormat = "text",
) -> dict[str, object]:
    """Construct a standard-library logging configuration."""
    return {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "structured": {
                "()": "alder.logging.make_formatter",
                "service_name": service_name,
                "runtime": runtime,
                "log_format": log_format,
            },
        },
        "handlers": {
            "discard": {"class": "logging.NullHandler"},
            "stdout": {
                "class": "logging.StreamHandler",
                "formatter": "structured",
                "stream": "ext://sys.stdout",
                "level": level,
            },
        },
        "root": {
            "handlers": ["stdout"],
            "level": level,
        },
        "loggers": {
            **{
                name: {
                    "handlers": [],
                    "level": "NOTSET",
                    "propagate": True,
                }
                for name in (
                    "uvicorn",
                    "uvicorn.error",
                    "uvicorn.access",
                    "fastapi",
                )
            },
            **{
                name: {
                    "handlers": ["discard"],
                    "level": "NOTSET",
                    "propagate": False,
                }
                for name in ("httpx2", "httpcore2")
            },
        },
    }


def configure_logging(
    *,
    runtime: str,
    service_name: str = "alder",
    level: LogLevel = "INFO",
    log_format: LogFormat = "text",
) -> None:
    """Apply the logging configuration to the current runtime."""
    dictConfig(
        logging_config(
            runtime=runtime,
            service_name=service_name,
            level=level,
            log_format=log_format,
        )
    )
