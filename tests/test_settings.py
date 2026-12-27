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
    monkeypatch.setenv("ALDER_LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("ALDER_LOG_FORMAT", "json")


@pytest.fixture
def clear_env_vars(monkeypatch) -> None:  # noqa: ANN001
    """Fixture to clear environment variables for testing."""
    monkeypatch.delenv("ALDER_TITLE", raising=False)
    monkeypatch.delenv("ALDER_VERSION", raising=False)
    monkeypatch.delenv("ALDER_LOG_LEVEL", raising=False)
    monkeypatch.delenv("ALDER_LOG_FORMAT", raising=False)


def test_app_settings_with_env_vars(set_env_vars: None) -> None:
    """R-BICEP: Right."""
    settings = AppSettings()
    assert settings.title == "Test Application"
    assert settings.version == "0.1.0"
    assert settings.log_level == "DEBUG"
    assert settings.log_format == "json"


def test_app_settings_with_no_env_vars(clear_env_vars: None) -> None:
    """R-BICEP: Right."""
    settings = AppSettings()
    assert settings.title == "Alder"
    assert settings.version == "0.1.0"
    assert settings.log_level == "INFO"
    assert settings.log_format == "text"


@pytest.mark.parametrize(
    ("title", "version", "log_level", "log_format"),
    [
        pytest.param(
            "Banana",
            "0.1.0",
            "DEBUG",
            "json",
            id="valid_env_vars",
        ),
        pytest.param(
            "Orange",
            "0.2.0",
            "INFO",
            "text",
            id="valid_env_vars_2",
        ),
        pytest.param(
            "My App",
            "0.4",
            "WARN",
            "json",
            id="short_version",
        ),
        pytest.param(
            "My App",
            "1.0.0",
            "INFO",
            "json",
            id="valid_version_and_title",
        ),
        pytest.param(
            "Another App",
            "2.5.3",
            "INFO",
            "text",
            id="valid_version_and_title_2",
        ),
        pytest.param(
            None,
            "1.0.0",
            "INFO",
            "text",
            id="none_title",
        ),
        pytest.param(
            "My App",
            None,
            "INFO",
            "text",
            id="none_version",
        ),
    ],
)
def test_app_settings_with_various_env_vars(
    monkeypatch,  # noqa: ANN001
    title: str | None,
    version: str | None,
    log_level: str | None,
    log_format: str | None,
) -> None:
    """R-BICEP: Right."""
    monkeypatch.setenv("ALDER_TITLE", str(title))
    monkeypatch.setenv("ALDER_VERSION", str(version))
    monkeypatch.setenv("ALDER_LOG_LEVEL", str(log_level))
    monkeypatch.setenv("ALDER_LOG_FORMAT", str(log_format))
    settings = AppSettings()
    assert settings.title == str(title)
    assert settings.version == str(version)
    assert settings.log_level == str(log_level)
    assert settings.log_format == str(log_format)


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


@pytest.mark.parametrize(
    ("log_level", "log_format"),
    [
        pytest.param("INVALID", "text", id="invalid_log_level"),
        pytest.param("DEBUG", "INVALID", id="invalid_log_format"),
        pytest.param("INVALID", "INVALID", id="invalid_log_level_and_format"),
    ],
)
def test_app_settings_with_invalid_logging_env_vars(
    monkeypatch,  # noqa: ANN001
    log_level: str,
    log_format: str,
) -> None:
    """R-BICEP: Right."""
    monkeypatch.setenv("ALDER_LOG_LEVEL", log_level)
    monkeypatch.setenv("ALDER_LOG_FORMAT", log_format)

    with pytest.raises(ValidationError):
        AppSettings()
