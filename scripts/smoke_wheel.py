"""Smoke-test an Alder wheel installed in an isolated environment."""

import http.client
import socket
import subprocess
import sys
import time
from http import HTTPStatus
from pathlib import Path


def fetch(port: int, path: str) -> bytes:
    """Fetch a path from the running local app."""
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=2)
    try:
        connection.request("GET", path)
        response = connection.getresponse()
        if response.status != HTTPStatus.OK:
            raise RuntimeError(f"Unexpected HTTP status: {response.status}")
        return response.read()
    finally:
        connection.close()


def wait_for_start(process: subprocess.Popen[bytes], port: int) -> None:
    """Wait for the app to return a healthy response."""
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError("The installed Alder web app exited early.")
        try:
            health = fetch(port, "/health")
        except OSError:
            time.sleep(0.25)
            continue
        if health != b'{"status":"ok"}':
            raise RuntimeError(f"Unexpected health response: {health!r}")
        return
    raise RuntimeError("The installed Alder web app did not start.")


def main() -> None:
    """Start the installed app and check its public endpoints."""
    repository = Path(__file__).resolve().parents[1]
    if Path.cwd().is_relative_to(repository):
        raise SystemExit(
            "Run this smoke test from outside the source checkout."
        )

    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]

    # The executable and arguments are fixed; no untrusted input is executed.
    process = subprocess.Popen(  # noqa: S603
        [
            sys.executable,
            "-m",
            "alder.web",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
        ],
        cwd=Path.cwd(),
    )
    try:
        wait_for_start(process, port)
        page = fetch(port, "/")
        for expected in (
            b"<!DOCTYPE html>",
            b"<h1>Alder</h1>",
            b"This is the main content of the page.",
        ):
            if expected not in page:
                raise RuntimeError(f"Rendered page is missing {expected!r}.")

        styles = fetch(port, "/static/head-styles.css")
        if b"--background-color" not in styles:
            raise RuntimeError("The packaged stylesheet is missing.")

        script = fetch(port, "/js/htmx.min.js")
        if not script:
            raise RuntimeError("The packaged JavaScript asset is empty.")
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


if __name__ == "__main__":
    main()
