"""Generate and resolve namespaced domain identifiers."""

from enum import StrEnum
from uuid import UUID, uuid4


class IdentifierNamespace(StrEnum):
    """Recognised namespaces for domain identities."""

    HOUSEHOLD = "household"
    MEMBER = "member"
    MEMBERSHIP = "membership"
    SPACE = "space"
    ACTIVITY = "activity"
    CALENDAR = "calendar"
    EVENT = "event"
    OCCURRENCE = "occurrence"


def format_identifier(namespace: IdentifierNamespace, value: UUID) -> str:
    """Format a UUID as a namespaced domain identifier.

    Args:
        namespace: The kind of object or occurrence being identified.
        value: A random UUIDv4 or deterministic UUIDv5.

    Returns:
        A canonical, lower-case namespaced identifier.

    Raises:
        ValueError: If the namespace or UUID version is unsupported.

    """
    try:
        namespace = IdentifierNamespace(namespace)
    except ValueError:
        raise ValueError("Expected a recognised identifier namespace") from None
    if not isinstance(value, UUID) or value.version not in (4, 5):
        raise ValueError("Expected UUIDv4 or UUIDv5")
    return f"{namespace}-{value}"


def generate_identifier(namespace: IdentifierNamespace) -> str:
    """Generate a new domain identifier.

    Args:
        namespace: The kind of object or occurrence being created.

    Returns:
        A namespaced random UUIDv4.

    Raises:
        ValueError: If the namespace is unsupported.

    """
    return format_identifier(namespace, uuid4())


def parse_identifier(
    identifier: str, *expected: IdentifierNamespace
) -> tuple[IdentifierNamespace, UUID]:
    """Parse a canonical namespaced identifier.

    Args:
        identifier: The identifier to resolve.
        expected: Permitted namespaces, or none to accept any recognised one.

    Returns:
        The recognised namespace and UUID.

    Raises:
        ValueError: If the namespace or UUID is invalid,
            the identifier is noncanonical,
            or the namespace is outside the permitted set.

    """
    if not isinstance(identifier, str):
        raise ValueError("Expected a namespaced UUID string")

    prefix, _, suffix = identifier.partition("-")
    try:
        namespace = IdentifierNamespace(prefix)
        value = UUID(suffix)
    except ValueError:
        raise ValueError("Expected a recognised namespace and UUID") from None

    if format_identifier(namespace, value) != identifier:
        raise ValueError("Expected a canonical namespaced UUID")
    if expected and namespace not in expected:
        raise ValueError("Unexpected identifier namespace")

    return namespace, value


def validate_identifier(identifier: str, *expected: IdentifierNamespace) -> str:
    """Validate an identifier without changing its value.

    Args:
        identifier: The identifier to validate.
        expected: Permitted namespaces, or none to accept any recognised one.

    Returns:
        The original identifier.

    Raises:
        ValueError: If the namespace or UUID is invalid or unexpected.

    """
    parse_identifier(identifier, *expected)
    return identifier
