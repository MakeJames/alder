"""Smoke-test an Alder wheel installed in an isolated environment."""

import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen


def fetch(base_url: str, path: str) -> bytes:
    """Fetch a URL from the running app."""
    with urlopen(f"{base_url}{path}", timeout=2) as response:
        return response.read()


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

    process = subprocess.Popen(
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
    base_url = f"http://127.0.0.1:{port}"

    try:
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            if process.poll() is not None:
                raise RuntimeError("The installed Alder web app exited early.")
            try:
                health = fetch(base_url, "/health")
            except TimeoutError, URLError:
                time.sleep(0.25)
                continue
            if health != b'{"status":"ok"}':
                raise RuntimeError(f"Unexpected health response: {health!r}")
            break
        else:
            raise RuntimeError("The installed Alder web app did not start.")

        page = fetch(base_url, "/")
        for expected in (
            b"<!DOCTYPE html>",
            b"<h1>Alder</h1>",
            b"This is the main content of the page.",
        ):
            if expected not in page:
                raise RuntimeError(f"Rendered page is missing {expected!r}.")

        styles = fetch(base_url, "/static/head-styles.css")
        if b"--background-color" not in styles:
            raise RuntimeError("The packaged stylesheet is missing.")

        script = fetch(base_url, "/js/htmx.min.js")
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
