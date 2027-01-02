"""Test CouchDB document request and response boundaries."""

import json
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import replace
from unittest.mock import Mock

import httpx2
import pytest
from pydantic import ValidationError
from structlog.testing import capture_logs

from alder.persistence.couchdb import CouchDBDocumentClient, open_couchdb
from alder.persistence.document import Document
from alder.persistence.errors import (
    DocumentConflictError,
    DocumentNotFoundError,
    DocumentTransportError,
)
from tests.persistence.test_couchdb_connection import (
    DATABASE,
    config,
    responses,
)

IDENTIFIER = "fixture-private-document"
REVISION = "1-before"


@contextmanager
def connection_for(
    handler: Callable[[httpx2.Request], httpx2.Response],
) -> Iterator[CouchDBDocumentClient]:
    """Answer startup readiness requests, then delegate document operations."""
    ready = iter(responses())

    def dispatch(request: httpx2.Request) -> httpx2.Response:
        path = next(ready, None)
        if path is not None:
            assert request.url.path == path
            return httpx2.Response(200, json=responses()[path])
        return handler(request)

    with open_couchdb(
        config(), transport=httpx2.MockTransport(dispatch)
    ) as client:
        yield client


def envelope(identifier: str = IDENTIFIER) -> dict:
    """Return one stored CouchDB document."""
    return {
        "_id": identifier,
        "_rev": REVISION,
        "data": {"items": ["original"]},
    }


def row(identifier: str = IDENTIFIER) -> dict:
    """Return one keyed bulk response row."""
    return {
        "key": identifier,
        "id": identifier,
        "value": {"rev": REVISION},
        "doc": envelope(identifier),
    }


def test_query_not_implemented() -> None:
    """R-BICEP: Error."""
    handler = Mock()
    with connection_for(handler) as client, pytest.raises(NotImplementedError):
        client.query({"type": "fixture"})
    handler.assert_not_called()


def test_check_uses_head() -> None:
    """R-BICEP: Right."""
    handler = Mock(return_value=httpx2.Response(200))
    with connection_for(handler) as client:
        assert client.check(IDENTIFIER)
    request = handler.call_args.args[0]
    assert request.method == "HEAD"
    assert request.url.path == f"/couch/{DATABASE}/{IDENTIFIER}"


def test_check_missing_checks_database() -> None:
    """R-BICEP: Boundary."""
    handler = Mock(
        side_effect=[
            httpx2.Response(404),
            httpx2.Response(200, json={"db_name": DATABASE}),
        ]
    )
    with connection_for(handler) as client:
        assert not client.check(IDENTIFIER)
    assert handler.call_args_list[1].args[0].url.path == f"/couch/{DATABASE}"


def test_get_missing_checks_database() -> None:
    """R-BICEP: Error."""
    handler = Mock(
        side_effect=[
            httpx2.Response(404),
            httpx2.Response(200, json={"db_name": DATABASE}),
        ]
    )
    with (
        connection_for(handler) as client,
        pytest.raises(DocumentNotFoundError) as error,
    ):
        client.get(IDENTIFIER)
    assert error.value.document_id == IDENTIFIER
    assert handler.call_args_list[1].args[0].url.path == f"/couch/{DATABASE}"


@pytest.mark.parametrize("operation", ["check", "get"])
def test_missing_database_is_provider_failure(operation: str) -> None:
    """R-BICEP: Error."""
    handler = Mock(side_effect=[httpx2.Response(404), httpx2.Response(404)])
    with (
        connection_for(handler) as client,
        pytest.raises(DocumentTransportError),
    ):
        getattr(client, operation)(IDENTIFIER)


def test_get_maps_envelope() -> None:
    """R-BICEP: Right."""
    handler = Mock(return_value=httpx2.Response(200, json=envelope()))
    with connection_for(handler) as client:
        assert client.get(IDENTIFIER) == Document(
            IDENTIFIER, {"items": ["original"]}, REVISION
        )
    assert handler.call_args.args[0].method == "GET"


@pytest.mark.parametrize(
    "payload",
    [
        {"_id": IDENTIFIER, "data": {}},
        {"_id": "another", "_rev": REVISION, "data": {}},
        {"_id": IDENTIFIER, "_rev": "", "data": {}},
        {"_id": IDENTIFIER, "_rev": REVISION, "data": []},
        {"_id": IDENTIFIER, "_rev": REVISION, "data": {}, "_deleted": True},
    ],
)
def test_invalid_document_envelope(payload: dict) -> None:
    """R-BICEP: Error."""
    handler = Mock(return_value=httpx2.Response(200, json=payload))
    with (
        connection_for(handler) as client,
        pytest.raises(DocumentTransportError, match="response invalid"),
    ):
        client.get(IDENTIFIER)


def test_malformed_json() -> None:
    """R-BICEP: Error."""
    handler = Mock(return_value=httpx2.Response(200, text="not json"))
    with (
        connection_for(handler) as client,
        pytest.raises(DocumentTransportError, match="response invalid"),
    ):
        client.get(IDENTIFIER)


def test_fetch_empty_makes_no_request() -> None:
    """R-BICEP: Boundary."""
    handler = Mock()
    with connection_for(handler) as client:
        assert client.fetch([]) == []
    handler.assert_not_called()


def test_fetch_order_and_independent_copies() -> None:
    """R-BICEP: Right."""
    keys = ["other", IDENTIFIER, "other"]
    handler = Mock(
        return_value=httpx2.Response(
            200, json={"rows": [row(key) for key in keys]}
        )
    )
    with connection_for(handler) as client:
        documents = client.fetch(keys)
    request = handler.call_args.args[0]
    assert request.method == "POST"
    assert request.url.path == f"/couch/{DATABASE}/_all_docs"
    assert json.loads(request.content) == {"keys": keys, "include_docs": True}
    assert [document.document_id for document in documents] == keys
    items = documents[0].data["items"]
    assert isinstance(items, list)
    items.append("changed")
    assert documents[2].data == {"items": ["original"]}


@pytest.mark.parametrize(
    "missing",
    [
        {"key": IDENTIFIER, "error": "not_found"},
        {
            "key": IDENTIFIER,
            "id": IDENTIFIER,
            "value": {"rev": REVISION, "deleted": True},
            "doc": None,
        },
    ],
)
def test_fetch_missing_first_in_request_order(missing: dict) -> None:
    """R-BICEP: Error."""
    handler = Mock(
        return_value=httpx2.Response(
            200,
            json={"rows": [missing, {"key": "other", "error": "not_found"}]},
        )
    )
    with (
        connection_for(handler) as client,
        pytest.raises(DocumentNotFoundError) as error,
    ):
        client.fetch([IDENTIFIER, "other"])
    assert error.value.document_id == IDENTIFIER


@pytest.mark.parametrize(
    "rows",
    [
        [],
        [row("other")],
        [{"key": IDENTIFIER, "error": "forbidden"}],
        [
            {
                "key": IDENTIFIER,
                "id": IDENTIFIER,
                "value": {"rev": REVISION},
                "doc": None,
            }
        ],
        [
            {
                "key": IDENTIFIER,
                "id": IDENTIFIER,
                "value": {"rev": "2-other"},
                "doc": envelope(),
            }
        ],
        [
            {
                "key": IDENTIFIER,
                "id": IDENTIFIER,
                "value": {"rev": REVISION},
                "doc": envelope("other"),
            }
        ],
        [
            {
                "key": IDENTIFIER,
                "id": IDENTIFIER,
                "value": {"rev": REVISION},
                "doc": {"data": []},
            }
        ],
    ],
)
def test_invalid_bulk_rows(rows: list[dict]) -> None:
    """R-BICEP: Error."""
    handler = Mock(return_value=httpx2.Response(200, json={"rows": rows}))
    with (
        connection_for(handler) as client,
        pytest.raises(DocumentTransportError, match="response invalid"),
    ):
        client.fetch([IDENTIFIER])


def test_missing_database_on_bulk_request() -> None:
    """R-BICEP: Error."""
    with (
        connection_for(Mock(return_value=httpx2.Response(404))) as client,
        pytest.raises(DocumentTransportError),
    ):
        client.fetch([IDENTIFIER])


def test_put_create() -> None:
    """R-BICEP: Right."""
    handler = Mock(
        return_value=httpx2.Response(
            201, json={"ok": True, "id": IDENTIFIER, "rev": REVISION}
        )
    )
    incoming = Document(IDENTIFIER, {"items": ["original"]})
    with connection_for(handler) as client:
        stored = client.put(incoming)
    request = handler.call_args.args[0]
    assert request.method == "PUT"
    assert json.loads(request.content) == {
        "_id": IDENTIFIER,
        "data": incoming.data,
    }
    assert stored == Document(IDENTIFIER, incoming.data, REVISION)
    items = stored.data["items"]
    assert isinstance(items, list)
    items.append("changed")
    assert incoming.data == {"items": ["original"]}
    assert incoming.revision is None


def test_put_replace() -> None:
    """R-BICEP: Right."""
    handler = Mock(
        side_effect=[
            httpx2.Response(200),
            httpx2.Response(
                201, json={"ok": True, "id": IDENTIFIER, "rev": "2-after"}
            ),
        ]
    )
    incoming = Document(IDENTIFIER, {"name": "Changed"}, REVISION)
    with connection_for(handler) as client:
        updated = client.put(incoming)
    assert [call.args[0].method for call in handler.call_args_list] == [
        "HEAD",
        "PUT",
    ]
    assert json.loads(handler.call_args.args[0].content) == {
        "_id": IDENTIFIER,
        "_rev": REVISION,
        "data": incoming.data,
    }
    assert updated == replace(incoming, revision="2-after")


def test_put_create_conflict() -> None:
    """R-BICEP: Error."""
    handler = Mock(return_value=httpx2.Response(409))
    with (
        connection_for(handler) as client,
        pytest.raises(DocumentConflictError) as error,
    ):
        client.put(Document(IDENTIFIER, {}))
    assert error.value.document_id == IDENTIFIER
    handler.assert_called_once()


def test_put_replace_conflict() -> None:
    """R-BICEP: Error."""
    handler = Mock(side_effect=[httpx2.Response(200), httpx2.Response(409)])
    with (
        connection_for(handler) as client,
        pytest.raises(DocumentConflictError) as error,
    ):
        client.put(Document(IDENTIFIER, {}, REVISION))
    assert error.value.document_id == IDENTIFIER
    assert [call.args[0].method for call in handler.call_args_list] == [
        "HEAD",
        "PUT",
    ]


def test_put_invalid_revision_is_conflict() -> None:
    """R-BICEP: Error."""
    handler = Mock()
    with (
        connection_for(handler) as client,
        pytest.raises(DocumentConflictError),
    ):
        client.put(Document(IDENTIFIER, {}, "opaque"))
    handler.assert_not_called()


def test_put_missing_document_is_conflict() -> None:
    """R-BICEP: Error."""
    handler = Mock(
        side_effect=[
            httpx2.Response(404),
            httpx2.Response(200, json={"db_name": DATABASE}),
        ]
    )
    with (
        connection_for(handler) as client,
        pytest.raises(DocumentConflictError),
    ):
        client.put(Document(IDENTIFIER, {}, REVISION))

    assert [call.args[0].method for call in handler.call_args_list] == [
        "HEAD",
        "GET",
    ]


@pytest.mark.parametrize("status", [202, 400, 401, 403, 404, 500, 503])
def test_unconfirmed_write_is_provider_error(status: int) -> None:
    """R-BICEP: Error."""
    handler = Mock(return_value=httpx2.Response(status))
    with (
        connection_for(handler) as client,
        pytest.raises(DocumentTransportError, match=f"HTTP {status}"),
    ):
        client.put(Document(IDENTIFIER, {}))
    handler.assert_called_once()


@pytest.mark.parametrize(
    "payload",
    [
        {"ok": False, "id": IDENTIFIER, "rev": "2-after"},
        {"ok": True, "id": "other", "rev": "2-after"},
        {"ok": True, "id": IDENTIFIER, "rev": REVISION},
        {"ok": True, "id": IDENTIFIER, "rev": ""},
    ],
)
def test_invalid_write_confirmation(payload: dict) -> None:
    """R-BICEP: Error."""
    handler = Mock(
        side_effect=[httpx2.Response(200), httpx2.Response(201, json=payload)]
    )
    with (
        connection_for(handler) as client,
        pytest.raises(DocumentTransportError, match="response invalid"),
    ):
        client.put(Document(IDENTIFIER, {}, REVISION))
    assert [call.args[0].method for call in handler.call_args_list] == [
        "HEAD",
        "PUT",
    ]


def test_write_response_lost_is_not_retried() -> None:
    """R-BICEP: Error."""
    handler = Mock(
        side_effect=[
            httpx2.Response(200),
            httpx2.ReadTimeout("private-transport-error"),
        ]
    )
    with (
        capture_logs() as logs,
        connection_for(handler) as client,
        pytest.raises(DocumentTransportError, match="request failed") as error,
    ):
        client.put(
            Document(IDENTIFIER, {"private": "private-payload"}, REVISION)
        )
    assert [call.args[0].method for call in handler.call_args_list] == [
        "HEAD",
        "PUT",
    ]
    for secret in (
        IDENTIFIER,
        REVISION,
        "private-transport-error",
        "private-payload",
    ):
        assert secret not in repr(logs)
        assert secret not in str(error.value)


@pytest.mark.parametrize(
    "identifier", ["_security", "_all_docs", "_design/test", ".", ".."]
)
def test_reserved_endpoint_cannot_be_addressed(identifier: str) -> None:
    """R-BICEP: Error."""
    handler = Mock()
    with connection_for(handler) as client:
        with pytest.raises(ValueError, match="Unsupported"):
            client.check(identifier)
        with pytest.raises(ValueError, match="Unsupported"):
            client.get(identifier)
        with pytest.raises(ValueError, match="Unsupported"):
            client.fetch([identifier])
        with pytest.raises(ValueError, match="Unsupported"):
            client.put(Document(identifier, {}))
    handler.assert_not_called()


def test_nonfinite_payload_rejected_before_write() -> None:
    """R-BICEP: Error."""
    handler = Mock()
    with connection_for(handler) as client, pytest.raises(ValidationError):
        client.put(Document(IDENTIFIER, {"value": float("nan")}))
    handler.assert_not_called()


@pytest.mark.parametrize("operation", ["check", "get"])
def test_read_failure(operation: str) -> None:
    """R-BICEP: Error."""
    with (
        connection_for(Mock(return_value=httpx2.Response(503))) as client,
        pytest.raises(DocumentTransportError, match="HTTP 503"),
    ):
        getattr(client, operation)(IDENTIFIER)


def test_missing_database_on_replacement() -> None:
    """R-BICEP: Error."""
    handler = Mock(side_effect=[httpx2.Response(404), httpx2.Response(404)])
    with (
        connection_for(handler) as client,
        pytest.raises(DocumentTransportError),
    ):
        client.put(Document(IDENTIFIER, {}, REVISION))


def test_document_disappears_after_replacement_guard() -> None:
    """R-BICEP: Error."""
    handler = Mock(
        side_effect=[
            httpx2.Response(200),
            httpx2.Response(404),
            httpx2.Response(200, json={"db_name": DATABASE}),
        ]
    )
    with (
        connection_for(handler) as client,
        pytest.raises(DocumentConflictError),
    ):
        client.put(Document(IDENTIFIER, {}, REVISION))
    assert [call.args[0].method for call in handler.call_args_list] == [
        "HEAD",
        "PUT",
        "GET",
    ]
