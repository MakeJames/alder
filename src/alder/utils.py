"""Utility functions for Alder."""

import re

NON_BLANK_CHARACTER = re.compile(r"[^\s\u200b\ufeff]")


def is_blank(value: str) -> bool:
    """Determine whether a string contains only blank characters."""
    return NON_BLANK_CHARACTER.search(value.lstrip()) is None


def empty_string_to_none(value: str | None) -> str | None:
    """Normalise empty strings to None."""
    if value is None:
        return None
    if isinstance(value, str) and is_blank(value):
        return None
    return value
