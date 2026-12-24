"""Test the main.py module."""

import pytest

from fastapi.testclient import TestClient

from alder.main import app


@pytest.fixture
def client() -> TestClient:
    """Create a test client for the FastAPI app."""
    return TestClient(app)


def test_root_endpoint(client: TestClient) -> None:
    """Test the root endpoint returns a 200 status code."""
    ok_status = 200
    response = client.get("/")
    assert response.status_code == ok_status
