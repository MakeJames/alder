"""Tests for application settings."""

import pytest
from pydantic import ValidationError

from alder.settings import AppSettings
from alder.web.app import create_app


def test_settings_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    """Use application defaults when environment variables are unset."""
    monkeypatch.delenv("ALDER_TITLE", raising=False)
    monkeypatch.delenv("ALDER_VERSION", raising=False)

    settings = AppSettings()

    assert settings.title == "Alder"
    assert settings.version == "0.1.0"


def test_settings_load_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    """Load application settings from ALDER-prefixed environment variables."""
    monkeypatch.setenv("ALDER_TITLE", "Test Alder")
    monkeypatch.setenv("ALDER_VERSION", "1.2.3")

    settings = AppSettings()

    assert settings.title == "Test Alder"
    assert settings.version == "1.2.3"


def test_explicit_settings_override_environment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Prefer explicitly supplied settings over environment variables."""
    monkeypatch.setenv("ALDER_TITLE", "Environment title")
    settings = AppSettings(title="Injected title", version="2.0.0")

    app = create_app(settings=settings)

    assert app.title == "Injected title"
    assert app.version == "2.0.0"


def test_settings_reject_empty_title(monkeypatch: pytest.MonkeyPatch) -> None:
    """Reject invalid application settings loaded from the environment."""
    monkeypatch.setenv("ALDER_TITLE", "")

    with pytest.raises(ValidationError):
        AppSettings()
