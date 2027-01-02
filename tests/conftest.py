"""Pytest configuration file for fixtures and hooks."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from alder.web.app import create_app


@pytest.fixture(scope="session")
def session_client() -> Iterator[TestClient]:
    """Fixture for creating a TestClient instance."""
    app = create_app()
    with TestClient(app) as client:
        yield client
