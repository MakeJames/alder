"""Smoke-test the scheduler executable module."""

import json
import os
import subprocess
import sys


def test_scheduler_module_once_smoke() -> None:
    """Run the scheduler module without starting an indefinite process."""
    environment = os.environ.copy()
    for key in list(environment):
        if key.startswith("ALDER_"):
            del environment[key]
    environment["ALDER_LOG_FORMAT"] = "json"

    result = subprocess.run(
        [sys.executable, "-m", "alder.scheduler", "--once"],
        capture_output=True,
        check=True,
        env=environment,
        text=True,
        timeout=10,
    )

    events = [json.loads(line) for line in result.stdout.splitlines()]
    assert [event["event"] for event in events] == [
        "scheduler_started",
        "evaluation_not_configured",
        "scheduler_stopped",
    ]
    assert all(event["runtime"] == "scheduler" for event in events)
