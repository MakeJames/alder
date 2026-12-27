"""Test the scheduler runner."""

import logging
import signal
from threading import Event

import pytest

from alder.logging import logging_config
from alder.scheduler import runner


def test_run_scheduler_logs_lifecycle(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Report an idle one-shot lifecycle."""
    with caplog.at_level(logging.INFO):
        runner.run_scheduler(once=True)

    assert [record.message for record in caplog.records] == [
        "scheduler_started",
        "evaluation_not_configured",
        "scheduler_stopped",
    ]


def test_scheduler_logging_config_uses_scheduler_runtime() -> None:
    """Set scheduler runtime metadata in shared logging configuration."""
    configuration = logging_config(runtime="scheduler")

    assert configuration["formatters"]["structured"]["runtime"] == "scheduler"


def test_run_scheduler_waits_for_shutdown_signal(
    monkeypatch,  # noqa: ANN001
) -> None:
    """Wait idle until SIGTERM requests a graceful shutdown."""
    stop_event = Event()
    handlers: dict[signal.Signals, signal.Handlers] = {}
    restored: dict[signal.Signals, signal.Handlers] = {}
    original_handler = signal.SIG_DFL

    def set_handler(
        signum: signal.Signals,
        handler: signal.Handlers,
    ) -> signal.Handlers:
        if handler is original_handler:
            restored[signum] = handler
        else:
            handlers[signum] = handler
        return original_handler

    monkeypatch.setattr(runner, "Event", lambda: stop_event)
    monkeypatch.setattr(runner.signal, "signal", set_handler)
    monkeypatch.setattr(
        stop_event,
        "wait",
        lambda: handlers[signal.SIGTERM](signal.SIGTERM, None),
    )

    runner.run_scheduler()

    assert stop_event.is_set()
    assert set(handlers) == {signal.SIGINT, signal.SIGTERM}
    assert restored == {
        signal.SIGINT: original_handler,
        signal.SIGTERM: original_handler,
    }
