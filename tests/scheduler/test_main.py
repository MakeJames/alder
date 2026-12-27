"""Test the scheduler module entry point."""

import pytest

from alder.scheduler.__main__ import main


def test_main_defaults_to_long_running_mode(mocker) -> None:  # noqa: ANN001
    """Run the scheduler until it receives a shutdown signal by default."""
    run_scheduler = mocker.patch("alder.scheduler.__main__.run_scheduler")
    mocker.patch("alder.scheduler.__main__.configure_logging")

    main([])

    run_scheduler.assert_called_once_with(once=False, configure_logging=False)


def test_main_accepts_once_argument(mocker) -> None:  # noqa: ANN001
    """Run one bounded idle cycle when requested."""
    run_scheduler = mocker.patch("alder.scheduler.__main__.run_scheduler")
    mocker.patch("alder.scheduler.__main__.configure_logging")

    main(["--once"])

    run_scheduler.assert_called_once_with(once=True, configure_logging=False)


@pytest.mark.parametrize(
    ("args", "level"),
    [
        ([], "DEBUG"),
        (["--log-level", "ERROR"], "ERROR"),
    ],
)
def test_main_configures_logging(
    monkeypatch,  # noqa: ANN001
    mocker,  # noqa: ANN001
    args: list[str],
    level: str,
) -> None:
    """Use settings defaults and allow the CLI to override the log level."""
    monkeypatch.setenv("ALDER_TITLE", "Test Alder")
    monkeypatch.setenv("ALDER_LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("ALDER_LOG_FORMAT", "json")
    configure_logging = mocker.patch(
        "alder.scheduler.__main__.configure_logging"
    )
    mocker.patch("alder.scheduler.__main__.run_scheduler")

    main(args)

    configure_logging.assert_called_once_with(
        runtime="scheduler",
        service_name="test alder",
        level=level,
        log_format="json",
    )


def test_main_rejects_invalid_log_level(mocker) -> None:  # noqa: ANN001
    """Reject unsupported log levels without starting the scheduler."""
    argparse_error_exit_code = 2
    configure_logging = mocker.patch(
        "alder.scheduler.__main__.configure_logging"
    )
    run_scheduler = mocker.patch("alder.scheduler.__main__.run_scheduler")

    with pytest.raises(SystemExit) as exc_info:
        main(["--log-level", "INVALID"])

    assert exc_info.value.code == argparse_error_exit_code
    configure_logging.assert_not_called()
    run_scheduler.assert_not_called()
