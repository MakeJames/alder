"""Shared domain models and utilities for the application."""

from typing import Annotated

from pydantic import Field

type Identifier = Annotated[
    str,
    Field(
        min_length=1,
        pattern=r"^[a-zA-Z0-9_-]+$",
    ),
]

type Markdown = Annotated[
    str,
    Field(
        min_length=1,
        description="A string containing Markdown-formatted text.",
    ),
]
