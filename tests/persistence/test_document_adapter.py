"""Test validation of document envelopes at the persistence boundary."""

import json
from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from alder.persistence.document import DOCUMENT_ADAPTER, Document


@pytest.mark.parametrize("encoding", ["python", "json"])
def test_document_adapter(encoding: str) -> None:
    """Validate an envelope and preserve its JSON data."""
    payload = {
        "document_id": "activity-1",
        "revision": "opaque",
        "data": {
            "name": "Kitchen",
            "items": [True, 1, 1.25, None, {"note": "Dust"}],
        },
    }
    if encoding == "python":
        doc = DOCUMENT_ADAPTER.validate_python(payload, extra="forbid")
    else:
        doc = DOCUMENT_ADAPTER.validate_json(
            json.dumps(payload), extra="forbid"
        )
    assert isinstance(doc, Document)
    assert doc.document_id == payload["document_id"]
    assert doc.revision == payload["revision"]
    assert doc.data == payload["data"]
    assert isinstance(doc.data["items"], list)
    assert doc.data["items"][0] is True


def test_document_adapter_defaults_revision() -> None:
    """A new document defaults to an absent revision."""
    doc = DOCUMENT_ADAPTER.validate_python(
        {"document_id": "activity-1", "data": {}}, extra="forbid"
    )
    assert doc == Document("activity-1", {})


@pytest.mark.parametrize(
    "payload",
    [
        {"data": {}},
        {"document_id": "activity-1"},
        {"document_id": "", "data": {}},
        {"document_id": 1, "data": {}},
        {"document_id": "activity-1", "data": [], "revision": "opaque"},
        {"document_id": "activity-1", "data": {}, "revision": ""},
        {"document_id": "activity-1", "data": {}, "revision": 1},
        {"document_id": "activity-1", "data": {}, "unexpected": True},
        {"document_id": "activity-1", "data": {"bad": object()}},
        {
            "document_id": "activity-1",
            "data": {"bad": datetime(2027, 1, 1, tzinfo=UTC)},
        },
        {"document_id": "activity-1", "data": {"bad": float("nan")}},
        {"document_id": "activity-1", "data": {"bad": float("inf")}},
    ],
)
def test_document_adapter_rejects_invalid_envelope(
    payload: dict[str, object],
) -> None:
    """Report invalid metadata, unknown fields and non-JSON payload values."""
    with pytest.raises(ValidationError):
        DOCUMENT_ADAPTER.validate_python(payload, extra="forbid")


def test_document_adapter_serialisation() -> None:
    """Round-trip a document as JSON through the same adapter."""
    original = Document(
        "activity-1", {"name": "Kitchen", "details": {"effort": 3}}, "opaque"
    )
    encoded = DOCUMENT_ADAPTER.dump_json(original)
    assert DOCUMENT_ADAPTER.validate_json(encoded, extra="forbid") == original
