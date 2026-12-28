"""Shared domain models and utilities for the application."""

from typing import Annotated

from pydantic import Field

Identifier = Annotated[
    str,
    Field(
        min_length=1,
        pattern=r"^[a-zA-Z0-9_-]+$",
    ),
]
