"""Test the main.py module."""

from typing import Annotated

import pytest
from fastapi import Depends, status
from fastapi.testclient import TestClient

from alder.domain.household import Household
from alder.persistence import FixtureSource, Persistence
from alder.settings import AppSettings
from alder.web.app import create_app
from alder.web.dependencies import get_db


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


def test_web_database_lifecycle(monkeypatch: pytest.MonkeyPatch) -> None:
    """R-BICEP: Right."""
    monkeypatch.setenv("ALDER_DB", "memory")
    monkeypatch.setenv("ALDER_DB_FIXTURES", "local")
    app = create_app()

    @app.get("/test-db")
    def read_db(db: Annotated[Persistence, Depends(get_db)]) -> list[str]:
        return sorted(row.model.name for row in db.households.list())

    assert not hasattr(app.state, "db")
    with TestClient(app) as client:
        first = app.state.db
        response = client.get("/test-db")
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == [
            "Bathhouse",
            "The Addams Family",
            "The Healer Family",
            "The Potts",
        ]
        client.get("/test-db")
        assert app.state.db is first
    assert not hasattr(app.state, "db")


def test_web_restarts_with_fresh_database() -> None:
    """R-BICEP: Boundary."""
    app = create_app(settings=AppSettings(db_fixtures=FixtureSource.NONE))
    with TestClient(app):
        app.state.db.households.put(Household.create(name="Temporary"))
    with TestClient(app):
        assert app.state.db.households.list() == []
