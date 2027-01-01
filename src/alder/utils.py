"""Utility functions for Alder."""

import re
from datetime import UTC, datetime

import structlog

log = structlog.get_logger(__name__)

NON_BLANK_CHARACTER = re.compile(r"[^\s\u200b\ufeff]")

NULL_LITTERALS = frozenset(
    {
        "null",
        "none",
        "nil",
        "n/a",
        "na",
        "",
        "undefined",
    }
)


def is_blank(value: str) -> bool:
    """Determine whether a string contains only blank characters."""
    return NON_BLANK_CHARACTER.search(value.lstrip()) is None


def empty_string_to_none(value: object) -> object:
    """Normalise empty strings to None."""
    if value is None:
        return None

    if not isinstance(value, str):
        log.debug(
            "Expected String value is not a string",
            received_type=type(value).__name__,
        )
        return value

    if is_blank(value):
        return None
    return value


def normalise_string(value: object) -> object:
    """Normalise strings by stripping whitespace."""
    if not isinstance(value, str):
        log.debug(
            "Expected String value is not a string",
            received_type=type(value).__name__,
        )
        return value

    stripped_value = value.strip()

    if is_blank(stripped_value):
        return None

    if stripped_value.casefold() in NULL_LITTERALS:
        return None

    return stripped_value


def as_utc(value: datetime) -> datetime:
    """Convert an aware timestamp to UTC.

    Args:
        value: A timestamp with a timezone.

    Returns:
        The same instant in UTC.

    Raises:
        ValueError: If the timestamp lacks a timezone.

    """
    if value.utcoffset() is None:
        raise ValueError("Timestamp must include a timezone")
    return value.astimezone(UTC)
