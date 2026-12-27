"""Test the main.py module."""

from fastapi import status
from fastapi.testclient import TestClient

from alder.settings import AppSettings
from alder.web.app import create_app


def test_root_endpoint(session_client: TestClient) -> None:
    """R-BICEP: Right."""
    response = session_client.get("/")
    assert response.status_code == status.HTTP_200_OK


def test_htmx_script_inclusion(session_client: TestClient) -> None:
    """R-BICEP: Right."""
    response = session_client.get("/")
    assert b'<script src="/js/htmx.min.js"></script>' in response.content


def test_htmx_script_available(session_client: TestClient) -> None:
    """R-BICEP: Right."""
    response = session_client.get("/js/htmx.min.js")
    assert response.status_code == status.HTTP_200_OK


def test_create_app_with_none_settings() -> None:
    """R-BICEP: Right."""
    settings = AppSettings()
    app = create_app(settings=None)
    assert app is not None
    assert app.title == settings.title


def test_create_app_with_custom_settings() -> None:
    """R-BICEP: Right."""
    settings = AppSettings(title="Custom Title")
    app = create_app(settings=settings)
    assert app is not None
    assert app.title == "Custom Title"


def test_health_endpoint(session_client: TestClient) -> None:
    """R-BICEP: Right."""
    response = session_client.get("/health")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"status": "ok"}
