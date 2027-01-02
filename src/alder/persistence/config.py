"""Provider selection and optional development fixture configuration."""

from dataclasses import dataclass
from enum import StrEnum


class PersistenceBackend(StrEnum):
    """Supported document providers."""

    MEMORY = "memory"


class FixtureSource(StrEnum):
    """Supported fixture sources."""

    NONE = "none"
    LOCAL = "local"


@dataclass(frozen=True, slots=True)
class PersistenceConfig:
    """Configuration for one persistence instance.

    Attributes:
        backend: The selected document provider.
        fixtures: The optional development fixture source.

    """

    backend: PersistenceBackend = PersistenceBackend.MEMORY
    fixtures: FixtureSource = FixtureSource.NONE
