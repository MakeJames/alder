"""Test namespaced UUID generation and validation."""

from typing import cast
from uuid import NAMESPACE_URL, UUID, uuid5

import pytest

from alder.domain.identifier import (
    IdentifierNamespace,
    format_identifier,
    generate_identifier,
    parse_identifier,
    validate_identifier,
)

RANDOM_UUID_VERSION = 4


@pytest.mark.parametrize("namespace", list(IdentifierNamespace))
def test_generate_identifier(namespace: IdentifierNamespace) -> None:
    """R-BICEP: Right."""
    identifier = generate_identifier(namespace)
    prefix, uuid = identifier.split("-", 1)
    assert prefix == namespace
    assert UUID(uuid).version == RANDOM_UUID_VERSION
    assert uuid == str(UUID(uuid))


def test_generate_distinct_identifiers() -> None:
    """R-BICEP: Right."""
    first = generate_identifier(IdentifierNamespace.HOUSEHOLD)
    second = generate_identifier(IdentifierNamespace.HOUSEHOLD)
    assert first != second


@pytest.mark.parametrize("namespace", list(IdentifierNamespace))
def test_identifier_round_trip(namespace: IdentifierNamespace) -> None:
    """R-BICEP: Inverse."""
    identifier = generate_identifier(namespace)
    parsed_namespace, value = parse_identifier(identifier)
    assert parsed_namespace is namespace
    assert format_identifier(parsed_namespace, value) == identifier


def test_deterministic_identifier() -> None:
    """R-BICEP: Cross-check."""
    value = uuid5(NAMESPACE_URL, "alder/fixtures/example/kitchen")
    identifier = format_identifier(IdentifierNamespace.SPACE, value)
    assert identifier == f"space-{value}"
    assert parse_identifier(identifier) == (IdentifierNamespace.SPACE, value)


def test_namespace_distinguishes_objects() -> None:
    """R-BICEP: Right."""
    value = uuid5(NAMESPACE_URL, "alder/fixtures/example")
    assert format_identifier(
        IdentifierNamespace.ACTIVITY, value
    ) != format_identifier(IdentifierNamespace.EVENT, value)


@pytest.mark.parametrize(
    "namespace", [IdentifierNamespace.ACTIVITY, IdentifierNamespace.CALENDAR]
)
def test_multiple_permitted_namespaces(namespace: IdentifierNamespace) -> None:
    """R-BICEP: Boundary."""
    identifier = generate_identifier(namespace)
    assert (
        validate_identifier(
            identifier,
            IdentifierNamespace.ACTIVITY,
            IdentifierNamespace.CALENDAR,
        )
        == identifier
    )


def test_wrong_namespace() -> None:
    """R-BICEP: Error."""
    identifier = generate_identifier(IdentifierNamespace.HOUSEHOLD)
    with pytest.raises(ValueError, match="Unexpected identifier namespace"):
        validate_identifier(identifier, IdentifierNamespace.EVENT)


@pytest.mark.parametrize(
    "identifier",
    [
        "",
        "household-",
        "household-name",
        "unknown-550e8400-e29b-41d4-a716-446655440000",
        "550e8400-e29b-41d4-a716-446655440000",
        "HOUSEHOLD-550e8400-e29b-41d4-a716-446655440000",
        "household-550E8400-E29B-41D4-A716-446655440000",
        "household-550e8400e29b41d4a716446655440000",
        "household-{550e8400-e29b-41d4-a716-446655440000}",
        "household-urn:uuid:550e8400-e29b-41d4-a716-446655440000",
        "household-550e8400-e29b-41d4-a716-446655440000 ",
        " household-550e8400-e29b-41d4-a716-446655440000",
        "household-00000000-0000-0000-0000-000000000000",
        "household-ffffffff-ffff-ffff-ffff-ffffffffffff",
        "household-550e8400-e29b-11d4-a716-446655440000",
        "household-550e8400-e29b-41d4-0716-446655440000",
    ],
)
def test_invalid_identifier(identifier: str) -> None:
    """R-BICEP: Error."""
    with pytest.raises(ValueError, match="Expected"):
        parse_identifier(identifier)


@pytest.mark.parametrize(
    "value",
    [
        UUID("00000000-0000-0000-0000-000000000000"),
        UUID("550e8400-e29b-11d4-a716-446655440000"),
    ],
)
def test_format_rejects_unsupported_uuid(value: UUID) -> None:
    """R-BICEP: Error."""
    with pytest.raises(ValueError, match="Expected UUIDv4 or UUIDv5"):
        format_identifier(IdentifierNamespace.EVENT, value)


def test_nonstring_identifier() -> None:
    """R-BICEP: Error."""
    with pytest.raises(ValueError, match="Expected a namespaced UUID string"):
        parse_identifier(cast(str, None))


def test_unknown_format_namespace() -> None:
    """R-BICEP: Error."""
    value = uuid5(NAMESPACE_URL, "fixture")
    with pytest.raises(
        ValueError, match="Expected a recognised identifier namespace"
    ):
        format_identifier(cast(IdentifierNamespace, "unknown"), value)
