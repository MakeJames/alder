"""Test the methods and types of the domain shared module."""

import pytest
from pydantic import TypeAdapter, ValidationError

from alder.domain.shared import (
    Identifier,
    Markdown,
    Name,
    OptionalIdentifier,
    OptionalMarkdown,
)


@pytest.mark.parametrize(
    "value",
    [
        pytest.param("a" * 128, id="max_length"),
        pytest.param("a" * 1, id="min_length"),
        pytest.param("123e4567-e89b-12d3-a456-426614174000", id="uuid"),
        pytest.param(
            "prefix-123e4567-e89b-12d3-a456-426614174000",
            id="prefixed_uuid",
        ),
    ],
)
def test_identifier_valid(value: str) -> None:
    """R-BICEP: Right."""
    adapter = TypeAdapter(Identifier)

    assert adapter.validate_python(value) == value


@pytest.mark.parametrize(
    "value",
    [
        pytest.param("", id="empty_string"),
        pytest.param("   ", id="whitespace_string"),
        pytest.param("invalid_characters!@#$%^&*()", id="invalid_characters"),
        pytest.param("a" * 129, id="too_long"),
        pytest.param("a" + " " * 50, id="right_padded"),
        pytest.param(" " * 20 + "a", id="left_padded"),
        pytest.param(b"  binary_data  ", id="binary_data"),
    ],
)
def test_identifier_invalid_cases(value: str) -> None:
    """R-BICEP: Right."""
    adapter = TypeAdapter(Identifier)

    with pytest.raises(ValidationError):
        adapter.validate_python(value)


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


@pytest.mark.parametrize(
    "value",
    [
        pytest.param("a" * 128, id="max_length"),
        pytest.param("a" * 1, id="min_length"),
        pytest.param("123e4567-e89b-12d3-a456-426614174000", id="uuid"),
        pytest.param("prefix-123e4567-e89", id="prefixed_uuid"),
    ],
)
def test_optional_identifier_valid(value: str) -> None:
    """R-BICEP: Right."""
    adapter = TypeAdapter(OptionalIdentifier)

    assert adapter.validate_python(value) == value


@pytest.mark.parametrize(
    "value",
    [
        pytest.param("", id="empty_string"),
        pytest.param("   ", id="whitespace_string"),
    ],
)
def test_optional_identifier_empty_string_to_none(value: str) -> None:
    """R-BICEP: Boundary."""
    adapter = TypeAdapter(OptionalIdentifier)

    assert adapter.validate_python(value) is None


@pytest.mark.parametrize(
    "value",
    [
        pytest.param("a" * 129, id="too_long"),
        pytest.param("a" + " " * 50, id="right_padded"),
        pytest.param(" " * 20 + "a", id="left_padded"),
    ],
)
def test_optional_identifier_invalid_cases(value: str) -> None:
    """R-BICEP: Right."""
    adapter = TypeAdapter(OptionalIdentifier)

    with pytest.raises(ValidationError):
        adapter.validate_python(value)


# lets test the Name type as well
# validating strings with length between 1 and 255 characters
@pytest.mark.parametrize(
    "value",
    [
        pytest.param("a" * 255, id="max_length"),
        pytest.param("a" * 1, id="min_length"),
        pytest.param("John Doe", id="normal_name"),
        pytest.param("A box of Bananas!", id="special_characters"),
        pytest.param("O'Connor", id="apostrophe"),
        pytest.param("Anne-Marie", id="hyphen"),
        pytest.param("José", id="accented_character"),
    ],
)
def test_name_valid(value: str) -> None:
    """R-BICEP: Right."""
    adapter = TypeAdapter(Name)
    assert adapter.validate_python(value) == value


@pytest.mark.parametrize(
    "value",
    [
        pytest.param("", id="empty_string"),
        pytest.param("   ", id="whitespace_string"),
        pytest.param("a" * 256, id="too_long"),
        pytest.param(b"binary_data", id="binary_data"),
    ],
)
def test_name_invalid(value: str) -> None:
    """R-BICEP: Right."""
    adapter = TypeAdapter(Name)

    with pytest.raises(ValidationError):
        adapter.validate_python(value)
