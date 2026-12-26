"""Test the main.py module."""

from fastapi import status
from fastapi.testclient import TestClient


def test_root_endpoint(session_client: TestClient) -> None:
    """Test the root endpoint returns a 200 status code."""
    response = session_client.get("/")
    assert response.status_code == status.HTTP_200_OK


def test_htmx_script_inclusion(session_client: TestClient) -> None:
    """Test that the htmx script is included in the base template."""
    response = session_client.get("/")
    assert b'<script src="/js/htmx.min.js"></script>' in response.content


def test_htmx_script_available(session_client: TestClient) -> None:
    """Test that the htmx script is available and returns a 200 status code."""
    response = session_client.get("/js/htmx.min.js")
    assert response.status_code == status.HTTP_200_OK
