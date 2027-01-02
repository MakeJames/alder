"""Test CouchDB connection settings, readiness and diagnostic privacy."""

import base64
import json
import subprocess
import sys
from typing import Any
from unittest.mock import Mock

import httpx2
import pytest
from pydantic import ValidationError
from structlog.testing import capture_logs

from alder.persistence.couchdb import CouchDBConfig, open_couchdb
from alder.persistence.errors import DocumentTransportError

USERNAME = "fixture-member"
PASSWORD = "fixture-secret-password"  # noqa: S105
DATABASE = "fixture-database"


def config(**overrides: Any) -> CouchDBConfig:  # noqa: ANN401
    """Build test connection settings."""
    return CouchDBConfig.model_validate(
        {
            "url": "http://127.0.0.1:5984/couch",
            "database": DATABASE,
            "username": USERNAME,
            "password": PASSWORD,
            **overrides,
        }
    )


def responses(**overrides: Any) -> dict[str, dict]:  # noqa: ANN401
    """Return authenticated, member-scoped CouchDB readiness responses."""
    return {
        "/couch/_session": {
            "ok": True,
            "userCtx": {"name": USERNAME, "roles": ["household"]},
        },
        f"/couch/{DATABASE}": {"db_name": DATABASE},
        f"/couch/{DATABASE}/_security": {
            "admins": {"names": [], "roles": []},
            "members": {"names": [USERNAME], "roles": []},
        },
        **overrides,
    }


@pytest.mark.parametrize(
    "url",
    [
        "http://localhost:5984",
        "http://127.0.0.1:5984",
        "http://[::1]:5984",
        "https://db.example.test/couch",
    ],
)
def test_valid_connection_urls(url: str) -> None:
    """R-BICEP: Right."""
    assert config(url=url).url.scheme in ("http", "https")


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"url": "http://db.example.test:5984"}, "HTTPS"),
        (
            {"url": "https://user:password@db.example.test"},
            "credentials separately",
        ),
        ({"url": "https://db.example.test?a=b"}, "query and fragment"),
        ({"url": "https://db.example.test#route"}, "query and fragment"),
        ({"database": "_users"}, "pattern"),
        ({"database": "UPPER"}, "pattern"),
        ({"username": ""}, "at least 1"),
        ({"username": "invalid:username"}, "pattern"),
        ({"password": ""}, "at least 1"),
        ({"timeout": 0}, "greater than"),
        ({"max_connections": 0}, "greater than"),
    ],
)
def test_invalid_connection_config(overrides: dict, message: str) -> None:
    """R-BICEP: Error."""
    with pytest.raises(ValidationError, match=message):
        config(**overrides)


def test_credentials_hidden_from_config() -> None:
    """R-BICEP: Cross-check."""
    assert PASSWORD not in repr(config())
    assert USERNAME not in repr(config())


def test_member_connection() -> None:
    """R-BICEP: Right."""
    requested = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        requested.append(request.url.path)
        expected = base64.b64encode(f"{USERNAME}:{PASSWORD}".encode()).decode()
        assert request.headers["Authorization"] == f"Basic {expected}"
        return httpx2.Response(200, json=responses()[request.url.path])

    transport = httpx2.MockTransport(handler)
    with open_couchdb(config(), transport=transport) as connection:
        connection.verify_ready()
    expected_paths = [
        "/couch/_session",
        f"/couch/{DATABASE}",
        f"/couch/{DATABASE}/_security",
    ]
    assert requested == expected_paths + expected_paths


def test_role_grants_member_access() -> None:
    """R-BICEP: Right."""
    data = responses(
        **{
            f"/couch/{DATABASE}/_security": {
                "admins": {},
                "members": {"roles": ["household"]},
            }
        }
    )
    with open_couchdb(
        config(),
        transport=httpx2.MockTransport(
            lambda request: httpx2.Response(200, json=data[request.url.path])
        ),
    ):
        pass


@pytest.mark.parametrize(
    ("override", "message"),
    [
        (
            {
                "/couch/_session": {
                    "ok": True,
                    "userCtx": {"name": USERNAME, "roles": ["_admin"]},
                }
            },
            "non-admin",
        ),
        (
            {
                "/couch/_session": {
                    "ok": True,
                    "userCtx": {"name": "other", "roles": []},
                }
            },
            "non-admin",
        ),
        (
            {
                "/couch/_session": {
                    "ok": True,
                    "userCtx": {"name": None, "roles": []},
                }
            },
            "response invalid",
        ),
        ({f"/couch/{DATABASE}": {"db_name": "other"}}, "unexpected database"),
        (
            {
                f"/couch/{DATABASE}/_security": {
                    "admins": {"names": [USERNAME]},
                    "members": {"names": [USERNAME]},
                }
            },
            "member-only",
        ),
        (
            {
                f"/couch/{DATABASE}/_security": {
                    "admins": {"roles": ["household"]},
                    "members": {"names": [USERNAME]},
                }
            },
            "member-only",
        ),
        (
            {f"/couch/{DATABASE}/_security": {"admins": {}, "members": {}}},
            "member-only",
        ),
        ({f"/couch/{DATABASE}/_security": {}}, "response invalid"),
    ],
)
def test_readiness_rejects_invalid_identity_or_permissions(
    override: dict, message: str
) -> None:
    """R-BICEP: Error."""
    data = responses(**override)
    transport = httpx2.MockTransport(
        lambda request: httpx2.Response(200, json=data[request.url.path])
    )
    with (
        pytest.raises(DocumentTransportError, match=message),
        open_couchdb(config(), transport=transport),
    ):
        pass


@pytest.mark.parametrize("status", [301, 401, 403, 404, 503])
def test_failed_readiness_response(status: int) -> None:
    """R-BICEP: Error."""
    transport = httpx2.MockTransport(
        lambda _request: httpx2.Response(
            status, text=PASSWORD, headers={"location": "https://other.test"}
        )
    )
    with (
        capture_logs() as logs,
        pytest.raises(DocumentTransportError, match=f"HTTP {status}") as error,
        open_couchdb(config(), transport=transport),
    ):
        pass
    assert PASSWORD not in repr(logs)
    assert USERNAME not in repr(logs)
    assert DATABASE not in repr(logs)
    assert PASSWORD not in str(error.value)


def test_connection_failure() -> None:
    """R-BICEP: Error."""

    def handler(request: httpx2.Request) -> httpx2.Response:
        raise httpx2.ConnectError(PASSWORD, request=request)

    with (
        capture_logs() as logs,
        pytest.raises(
            DocumentTransportError, match="readiness request failed"
        ) as error,
        open_couchdb(config(), transport=httpx2.MockTransport(handler)),
    ):
        pass
    assert PASSWORD not in repr(logs)
    assert PASSWORD not in str(error.value)
    assert error.value.__cause__ is None


def test_pool_closed_after_failed_readiness(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """R-BICEP: Error."""
    transport = httpx2.MockTransport(lambda _: httpx2.Response(503))
    close = Mock(wraps=transport.close)
    monkeypatch.setattr(transport, "close", close)
    with (
        pytest.raises(DocumentTransportError, match="HTTP 503"),
        open_couchdb(config(), transport=transport),
    ):
        pass
    close.assert_called_once_with()


def test_pool_closed_after_use(monkeypatch: pytest.MonkeyPatch) -> None:
    """R-BICEP: Right."""
    transport = httpx2.MockTransport(
        lambda request: httpx2.Response(200, json=responses()[request.url.path])
    )
    close = Mock(wraps=transport.close)
    monkeypatch.setattr(transport, "close", close)
    with open_couchdb(config(), transport=transport):
        close.assert_not_called()
    close.assert_called_once_with()


def test_runtime_http_logs_exclude_connection_details() -> None:
    """R-BICEP: Cross-check."""
    code = """
import httpx2
from alder.logging import configure_logging
from alder.persistence.couchdb import open_couchdb
from tests.persistence.test_couchdb_connection import config, responses

configure_logging(runtime="scheduler", level="DEBUG", log_format="json")
transport = httpx2.MockTransport(
    lambda request: httpx2.Response(200, json=responses()[request.url.path])
)
with open_couchdb(config(), transport=transport):
    pass
"""
    result = subprocess.run(  # noqa: S603
        [sys.executable, "-c", code],
        capture_output=True,
        text=True,
        check=True,
    )
    assert any(
        json.loads(line)["level"] == "info"
        for line in result.stdout.splitlines()
    )
    for private in (USERNAME, PASSWORD, DATABASE, "127.0.0.1:5984"):
        assert private not in result.stdout
        assert private not in result.stderr


def test_database_name_encoded_as_one_path_component() -> None:
    """R-BICEP: Boundary."""
    database = "fixture/segment"
    data = {
        b"/couch/_session": responses()["/couch/_session"],
        b"/couch/fixture%2Fsegment": {"db_name": database},
        b"/couch/fixture%2Fsegment/_security": responses()[
            f"/couch/{DATABASE}/_security"
        ],
    }
    requested = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        requested.append(request.url.raw_path)
        return httpx2.Response(200, json=data[request.url.raw_path])

    with open_couchdb(
        config(database=database), transport=httpx2.MockTransport(handler)
    ):
        pass
    assert requested == list(data)
