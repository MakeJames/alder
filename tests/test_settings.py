"""Test application runtime settings."""

from typing import Any

import pytest
from pydantic import ValidationError

from alder.settings import AppSettings


@pytest.fixture
def set_env_vars(monkeypatch) -> None:  # noqa: ANN001
    """Fixture to set environment variables for testing."""
    monkeypatch.setenv("ALDER_TITLE", "Test Application")
    monkeypatch.setenv("ALDER_VERSION", "0.1.0")


@pytest.fixture
def clear_env_vars(monkeypatch) -> None:  # noqa: ANN001
    """Fixture to clear environment variables for testing."""
    monkeypatch.delenv("ALDER_TITLE", raising=False)
    monkeypatch.delenv("ALDER_VERSION", raising=False)


def test_app_settings_with_env_vars(set_env_vars: None) -> None:
    """R-BICEP: Right."""
    settings = AppSettings()
    assert settings.title == "Test Application"
    assert settings.version == "0.1.0"


def test_app_settings_with_no_env_vars(clear_env_vars: None) -> None:
    """R-BICEP: Right."""
    settings = AppSettings()
    assert settings.title == "Alder"
    assert settings.version == "0.1.0"


@pytest.mark.parametrize(
    ("title", "version"),
    [
        pytest.param("My App", "0.4", id="short_version"),
        pytest.param("My App", "1.0.0", id="valid_version_and_title"),
        pytest.param("Another App", "2.5.3", id="valid_version_and_title_2"),
        pytest.param(None, "1.0.0", id="none_title"),
        pytest.param("My App", None, id="none_version"),
    ],
)
def test_app_settings_with_various_env_vars(
    monkeypatch,  # noqa: ANN001
    title: str | None,
    version: str | None,
) -> None:
    """R-BICEP: Right."""
    monkeypatch.setenv("ALDER_TITLE", str(title))
    monkeypatch.setenv("ALDER_VERSION", str(version))
    settings = AppSettings()
    assert settings.title == str(title)
    assert settings.version == str(version)


@pytest.mark.parametrize(
    ("title", "version"),
    [
        pytest.param("", "1.0.0", id="empty_title"),
        pytest.param("My App", "", id="empty_version"),
        pytest.param("", "", id="empty_title_and_version"),
    ],
)
def test_app_settings_with_invalid_env_vars(
    monkeypatch,  # noqa: ANN001
    title: Any,  # noqa: ANN401
    version: Any,  # noqa: ANN401
) -> None:
    """R-BICEP: Right."""
    if title is not None:
        monkeypatch.setenv("ALDER_TITLE", str(title))
    if version is not None:
        monkeypatch.setenv("ALDER_VERSION", str(version))

    with pytest.raises(ValidationError):
        AppSettings()
