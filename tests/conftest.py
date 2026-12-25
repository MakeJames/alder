"""Pytest configuration file for fixtures and hooks."""

import pytest

from fastapi.testclient import TestClient

from alder.main import app


@pytest.fixture(scope="session")
def session_client() -> TestClient:
    """Fixture for creating a TestClient instance."""
    return TestClient(app)
