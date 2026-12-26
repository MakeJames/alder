"""Pytest configuration file for fixtures and hooks."""

import pytest
from fastapi.testclient import TestClient

from alder.web.app import create_app


@pytest.fixture(scope="session")
def session_client() -> TestClient:
    """Fixture for creating a TestClient instance."""
    app = create_app()
    return TestClient(app)
