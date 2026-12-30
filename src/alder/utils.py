"""Utility functions for Alder."""

import re

NON_BLANK_CHARACTER = re.compile(r"[^\s\u200b\ufeff]")

NULL_LITTERALS = frozenset(
    {
        "null",
        "none",
        "nil",
        "n/a",
        "na",
        "nan",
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
        return value
    if is_blank(value):
        return None
    return value


def normalise_string(value: object) -> object:
    """Normalise strings by stripping whitespace."""
    if not isinstance(value, str):
        return value

    stripped_value = value.strip()

    if is_blank(stripped_value):
        return None

    if stripped_value.casefold() in NULL_LITTERALS:
        return None

    return stripped_value
