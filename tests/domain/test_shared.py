"""Test the methods and types of the domain shared module."""

import pytest
from pydantic import TypeAdapter, ValidationError

from alder.domain.shared import Markdown, OptionalMarkdown


@pytest.mark.parametrize("length", [1, 100, 10_000])
def test_markdown_valid(length: int) -> None:
    """R-BICEP: Boundary."""
    adapter = TypeAdapter(Markdown)
    value = "a" * length

    assert adapter.validate_python(value) == value


@pytest.mark.parametrize("length", [0, 10_001])
def test_markdown_invalid(length: int) -> None:
    """R-BICEP: Boundary."""
    adapter = TypeAdapter(Markdown)

    with pytest.raises(ValidationError):
        adapter.validate_python("a" * length)


@pytest.mark.parametrize("length", [10_001])
def test_optional_markdown_invalid(length: int) -> None:
    """R-BICEP: Boundary."""
    adapter = TypeAdapter(OptionalMarkdown)

    with pytest.raises(ValidationError):
        adapter.validate_python("a" * length)


@pytest.mark.parametrize("length", [1, 100, 10_000])
def test_optional_markdown_valid(length: int) -> None:
    """R-BICEP: Boundary."""
    adapter = TypeAdapter(OptionalMarkdown)
    value = "a" * length

    assert adapter.validate_python(value) == value


@pytest.mark.parametrize("value", ["", "   ", None])
def test_optional_markdown_empty_string_to_none(value: str | None) -> None:
    """R-BICEP: Boundary."""
    adapter = TypeAdapter(OptionalMarkdown)

    assert adapter.validate_python(value) is None
