"""Deterministic identifiers for test records."""

from uuid import NAMESPACE_URL, uuid5


def sample_id(label: str) -> str:
    """Return a stable namespaced UUID for a test label."""
    namespace, _, _ = label.partition("-")
    return f"{namespace}-{uuid5(NAMESPACE_URL, f'alder/tests/{label}')}"
