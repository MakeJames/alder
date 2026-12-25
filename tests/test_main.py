"""Test the main.py module."""

from fastapi import status
from fastapi.testclient import TestClient


def test_root_endpoint(session_client: TestClient) -> None:
    """Test the root endpoint returns a 200 status code."""
    response = session_client.get("/")
    assert response.status_code == status.HTTP_200_OK
