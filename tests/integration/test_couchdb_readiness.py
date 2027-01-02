"""Verify readiness against the real CouchDB HTTP API."""

import os
from uuid import uuid4

import httpx2
import pytest
from pydantic import SecretStr

from alder.persistence.couchdb import CouchDBConfig, open_couchdb
from alder.persistence.errors import DocumentTransportError

pytestmark = pytest.mark.integration


def test_provisioned_database_ready(couchdb_member: CouchDBConfig) -> None:
    """R-BICEP: Right."""
    with open_couchdb(couchdb_member) as connection:
        connection.verify_ready()


def test_missing_database(couchdb_member: CouchDBConfig) -> None:
    """R-BICEP: Error."""
    config = couchdb_member.model_copy(
        update={"database": f"alder-absent-{uuid4().hex}"}
    )
    with pytest.raises(DocumentTransportError), open_couchdb(config):
        pass


def test_invalid_password(couchdb_member: CouchDBConfig) -> None:
    """R-BICEP: Error."""
    config = couchdb_member.model_copy(
        update={"password": SecretStr("invalid")}
    )
    with pytest.raises(DocumentTransportError), open_couchdb(config):
        pass


def test_non_member_account(
    couchdb_admin: httpx2.Client, couchdb_member: CouchDBConfig
) -> None:
    """R-BICEP: Error."""
    couchdb_admin.put(
        f"{couchdb_member.database}/_security",
        json={
            "admins": {},
            "members": {"names": ["other-member"], "roles": []},
        },
    ).raise_for_status()
    with pytest.raises(DocumentTransportError), open_couchdb(couchdb_member):
        pass


def test_open_database_rejected(
    couchdb_admin: httpx2.Client, couchdb_member: CouchDBConfig
) -> None:
    """R-BICEP: Error."""
    couchdb_admin.put(
        f"{couchdb_member.database}/_security",
        json={"admins": {}, "members": {}},
    ).raise_for_status()
    with (
        pytest.raises(DocumentTransportError, match="member-only"),
        open_couchdb(couchdb_member),
    ):
        pass


def test_database_admin_rejected(
    couchdb_admin: httpx2.Client, couchdb_member: CouchDBConfig
) -> None:
    """R-BICEP: Error."""
    couchdb_admin.put(
        f"{couchdb_member.database}/_security",
        json={
            "admins": {"names": [couchdb_member.username], "roles": []},
            "members": {"names": [couchdb_member.username], "roles": []},
        },
    ).raise_for_status()
    with (
        pytest.raises(DocumentTransportError, match="member-only"),
        open_couchdb(couchdb_member),
    ):
        pass


def test_server_admin_rejected(couchdb_member: CouchDBConfig) -> None:
    """R-BICEP: Error."""
    config = couchdb_member.model_copy(
        update={
            "username": os.environ["ALDER_TEST_COUCHDB_USER"],
            "password": SecretStr(os.environ["ALDER_TEST_COUCHDB_PASSWORD"]),
        }
    )
    with (
        pytest.raises(DocumentTransportError, match="non-admin"),
        open_couchdb(config),
    ):
        pass
