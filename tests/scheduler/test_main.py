"""Test the Alder scheduler runtime entry point."""

import asyncio
import signal
from contextlib import nullcontext

import pytest
from pytest_mock import MockerFixture

from alder.logging import LogLevel
from alder.scheduler.__main__ import main, serve
from alder.scheduler.scheduler import Scheduler
from alder.settings import AppSettings


@pytest.mark.parametrize(
    ("args", "once", "log_level"),
    [
        pytest.param(
            [],
            False,
            "INFO",
            id="defaults",
        ),
        pytest.param(
            ["--once"],
            True,
            "INFO",
            id="single_evaluation",
        ),
        pytest.param(
            ["--log-level", "DEBUG"],
            False,
            "DEBUG",
            id="custom_log_level",
        ),
        pytest.param(
            ["--once", "--log-level", "WARN"],
            True,
            "WARN",
            id="combined_arguments",
        ),
    ],
)
def test_main_args(
    monkeypatch: pytest.MonkeyPatch,
    mocker: MockerFixture,
    args: list[str],
    once: bool,
    log_level: LogLevel,
) -> None:
    """CLI arguments are passed to the scheduler runtime."""
    monkeypatch.setenv("ALDER_LOG_LEVEL", "INFO")
    monkeypatch.setattr("sys.argv", ["alder.scheduler", *args])

    runtime = mocker.patch(
        "alder.scheduler.__main__.serve",
        autospec=True,
    )

    main()

    runtime.assert_awaited_once_with(
        settings=AppSettings(),
        log_level=log_level,
        once=once,
    )


@pytest.mark.parametrize(
    "args",
    [
        ["--log-level", "INVALID"],
        ["--unknown"],
    ],
)
def test_main_invalid_args(
    monkeypatch: pytest.MonkeyPatch,
    mocker: MockerFixture,
    args: list[str],
) -> None:
    """Invalid arguments prevent runtime execution."""
    monkeypatch.setenv("ALDER_LOG_LEVEL", "INFO")
    monkeypatch.setattr("sys.argv", ["alder.scheduler", *args])

    runtime = mocker.patch(
        "alder.scheduler.__main__.serve",
        autospec=True,
    )

    with pytest.raises(SystemExit) as exc:
        main()

    assert exc.value.code == 2  # noqa: PLR2004
    runtime.assert_not_called()


def test_serve_once(mocker: MockerFixture) -> None:
    """Single evaluation executes without signal handlers."""
    settings = AppSettings()
    scheduler = mocker.Mock(spec=Scheduler)

    factory = mocker.patch(
        "alder.scheduler.__main__.create_app",
        return_value=nullcontext(scheduler),
    )

    async def evaluate() -> None:
        loop = asyncio.get_running_loop()

        add_handler = mocker.patch.object(loop, "add_signal_handler")
        remove_handler = mocker.patch.object(loop, "remove_signal_handler")

        await serve(
            settings=settings,
            log_level="INFO",
            once=True,
        )

        add_handler.assert_not_called()
        remove_handler.assert_not_called()

    asyncio.run(evaluate())

    factory.assert_called_once_with(
        settings=settings,
        log_level="INFO",
    )

    scheduler.run_once.assert_awaited_once_with()
    scheduler.run.assert_not_awaited()


@pytest.mark.parametrize(
    "fails",
    [
        pytest.param(False, id="normal_shutdown"),
        pytest.param(True, id="runtime_failure"),
    ],
)
def test_serve_continuously(
    mocker: MockerFixture,
    fails: bool,
) -> None:
    """Continuous execution manages signal handlers safely."""
    settings = AppSettings()
    scheduler = mocker.Mock(spec=Scheduler)

    factory = mocker.patch(
        "alder.scheduler.__main__.create_app",
        return_value=nullcontext(scheduler),
    )

    if fails:
        scheduler.run.side_effect = RuntimeError("Scheduler failed")

    async def evaluate() -> None:
        loop = asyncio.get_running_loop()

        add_handler = mocker.patch.object(loop, "add_signal_handler")
        remove_handler = mocker.patch.object(loop, "remove_signal_handler")

        if fails:
            with pytest.raises(
                RuntimeError,
                match="Scheduler failed",
            ):
                await serve(
                    settings=settings,
                    log_level="INFO",
                    once=False,
                )
        else:
            await serve(
                settings=settings,
                log_level="INFO",
                once=False,
            )

        assert add_handler.call_args_list == [
            mocker.call(signal.SIGTERM, scheduler.stop),
            mocker.call(signal.SIGINT, scheduler.stop),
        ]

        assert remove_handler.call_args_list == [
            mocker.call(signal.SIGTERM),
            mocker.call(signal.SIGINT),
        ]

    asyncio.run(evaluate())

    factory.assert_called_once_with(
        settings=settings,
        log_level="INFO",
    )

    scheduler.run.assert_awaited_once_with()
    scheduler.run_once.assert_not_awaited()
