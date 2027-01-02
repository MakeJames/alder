"""Initialise persistence for the lifetime of an application runtime."""

from collections.abc import Iterator
from contextlib import contextmanager
from importlib import import_module

from alder.persistence.access import Persistence
from alder.persistence.config import (
    FixtureSource,
    PersistenceBackend,
    PersistenceConfig,
)
from alder.persistence.document import Document
from alder.persistence.fixtures import load_fixtures
from alder.persistence.memory import InMemoryDocumentClient


class PersistenceConfigurationError(ValueError):
    """Persistence cannot be initialised with the supplied configuration."""


def _local_documents() -> list[Document]:
    try:
        source = import_module("local_data")
    except ModuleNotFoundError as error:
        if error.name != "local_data":
            raise
        raise PersistenceConfigurationError(
            "Local fixtures require the Alder development checkout"
        ) from error
    return load_fixtures(
        source.HOUSEHOLDS, source.UNASSIGNED_MEMBERS
    ).documents()


@contextmanager
def open_persistence(
    config: PersistenceConfig,
) -> Iterator[Persistence]:
    """Initialise a configured client and its domain stores.

    Args:
        config: The backend and optional fixture source.

    Yields:
        Persistence access for the lifetime of the context.

    Raises:
        PersistenceConfigurationError: If the provider or fixture source
            is unsupported or unavailable.
        ValueError: If fixture definitions or domain records are invalid.

    """
    if config.backend != PersistenceBackend.MEMORY:
        raise PersistenceConfigurationError("Unsupported persistence backend")
    if config.fixtures == FixtureSource.LOCAL:
        documents = _local_documents()
    elif config.fixtures == FixtureSource.NONE:
        documents = []
    else:
        raise PersistenceConfigurationError("Unsupported fixture source")
    yield Persistence(InMemoryDocumentClient(documents))
