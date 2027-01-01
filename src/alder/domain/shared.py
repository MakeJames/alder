"""Shared domain models and utilities for the application."""

from datetime import UTC, datetime
from typing import Annotated

from pydantic import AfterValidator, AwareDatetime, BeforeValidator, Field

from alder.utils import empty_string_to_none, normalise_string

type Identifier = Annotated[
    str,
    Field(
        strict=True,
        min_length=1,
        max_length=128,
        pattern=r"^[a-zA-Z0-9_-]+$",
    ),
]

type OptionalIdentifier = Annotated[
    Identifier | None,
    BeforeValidator(empty_string_to_none),
]

type Markdown = Annotated[
    str,
    Field(
        min_length=1,
        max_length=10_000,
        description="A string containing Markdown-formatted text.",
    ),
]

type OptionalMarkdown = Annotated[
    Markdown | None,
    BeforeValidator(empty_string_to_none),
]

type Name = Annotated[
    str,
    Field(
        strict=True,
        min_length=1,
        max_length=255,
        description="A string containing a name.",
    ),
    BeforeValidator(normalise_string),
]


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


type UtcDatetime = Annotated[AwareDatetime, AfterValidator(as_utc)]
