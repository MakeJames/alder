"""Test the wheel smoke check's HTTP client."""

from http import HTTPStatus
from unittest.mock import MagicMock

import pytest
from pytest_mock import MockerFixture

from scripts.smoke_wheel import fetch


def test_fetch_uses_local_http(mocker: MockerFixture) -> None:
    """Fetch a successful response from the local app."""
    connection = mocker.patch("scripts.smoke_wheel.http.client.HTTPConnection")
    response = connection.return_value.getresponse.return_value
    response.status = HTTPStatus.OK
    response.read.return_value = b"ok"

    assert fetch(1234, "/health") == b"ok"
    connection.assert_called_once_with("127.0.0.1", 1234, timeout=2)
    connection.return_value.request.assert_called_once_with("GET", "/health")
    connection.return_value.close.assert_called_once()


@pytest.mark.parametrize("status", [HTTPStatus.FOUND, HTTPStatus.NOT_FOUND])
def test_fetch_rejects_non_ok_status(
    mocker: MockerFixture, status: HTTPStatus
) -> None:
    """Do not follow redirects or accept failed responses."""
    connection: MagicMock = mocker.patch(
        "scripts.smoke_wheel.http.client.HTTPConnection"
    )
    connection.return_value.getresponse.return_value.status = status

    with pytest.raises(RuntimeError, match="Unexpected HTTP status"):
        fetch(1234, "/health")

    connection.return_value.close.assert_called_once()
