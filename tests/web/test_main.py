"""Test the main module in the Alder web package."""

import pytest

from alder.logging import logging_config
from alder.settings import AppSettings
from alder.web.__main__ import main


# we need to monkey patch the environment variables
@pytest.fixture
def mock_env(monkeypatch) -> None:  # noqa: ANN001
    """Monkey patch the environment variables."""
    monkeypatch.setenv("ALDER_TITLE", "Alder")
    monkeypatch.setenv("ALDER_HOST", "127.0.0.1")
    monkeypatch.setenv("ALDER_PORT", "8080")
    monkeypatch.setenv("ALDER_LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("ALDER_LOG_FORMAT", "json")


@pytest.mark.parametrize(
    "args",
    [
        ["--host", "localhost", "--port", "8080", "--log-level", "DEBUG"],
        ["--host", "127.0.0.1", "--port", "8000", "--log-level", "INFO"],
        ["--reload"],
    ],
)
def test_main_args(monkeypatch, mocker, args, mock_env) -> None:  # noqa: ANN001
    """R-BICEP: Right."""
    monkeypatch.setattr("sys.argv", ["main.py"] + args)
    settings = AppSettings()

    run = mocker.patch(
        "alder.web.__main__.uvicorn.run",
        autospec=True,
    )

    host = (
        str(settings.host)
        if "--host" not in args
        else args[args.index("--host") + 1]
    )
    port = (
        settings.port
        if "--port" not in args
        else int(args[args.index("--port") + 1])
    )
    log_level = (
        settings.log_level
        if "--log-level" not in args
        else args[args.index("--log-level") + 1]
    )
    reload = "--reload" in args

    main()

    run.assert_called_once_with(
        "alder.web.app:create_app",
        factory=True,
        host=host,
        port=port,
        reload=reload,
        log_config=logging_config(
            runtime="web",
            service_name=settings.title.lower(),
            level=log_level,
            log_format=settings.log_format,
        ),
    )
