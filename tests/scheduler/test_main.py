"""Test the scheduler module entry point."""

from alder.scheduler.__main__ import main


def test_main_defaults_to_long_running_mode(mocker) -> None:  # noqa: ANN001
    """Run the scheduler until it receives a shutdown signal by default."""
    run_scheduler = mocker.patch("alder.scheduler.__main__.run_scheduler")

    main([])

    run_scheduler.assert_called_once_with(once=False)


def test_main_accepts_once_argument(mocker) -> None:  # noqa: ANN001
    """Run one bounded idle cycle when requested."""
    run_scheduler = mocker.patch("alder.scheduler.__main__.run_scheduler")

    main(["--once"])

    run_scheduler.assert_called_once_with(once=True)
