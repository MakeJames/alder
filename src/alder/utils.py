"""Utility functions for Alder."""

import re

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
    if not isinstance(value, str):
        log.debug("Expected String value is not a string", value=value)
        return value
    if is_blank(value):
        log.debug("Expected String value is blank, returning None", value=value)
        return None
    return value


def normalise_string(value: object) -> object:
    """Normalise strings by stripping whitespace."""
    if not isinstance(value, str):
        log.debug("Expected String value is not a string", value=value)
        return value

    stripped_value = value.strip()

    if is_blank(stripped_value):
        log.debug(
            (
                "Expected String value is blank after stripping whitespace, "
                "returning None"
            ),
            value=stripped_value,
        )
        return None

    if stripped_value.casefold() in NULL_LITTERALS:
        log.debug(
            "Expected String value is a null literal, returning None",
            value=stripped_value,
        )
        return None

    return stripped_value
