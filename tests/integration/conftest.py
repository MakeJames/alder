"""Provision disposable CouchDB records using test-only admin credentials."""

import os
from collections.abc import Iterator
from secrets import token_urlsafe
from time import monotonic, sleep
from urllib.parse import quote
from uuid import uuid4

import httpx2
import pytest

from alder.persistence.couchdb import CouchDBConfig


@pytest.fixture(scope="session")
def couchdb_admin() -> Iterator[httpx2.Client]:
    """Initialise system databases on a disposable loopback CouchDB."""
    if os.environ.get("ALDER_TEST_COUCHDB_DISPOSABLE") != "1":
        pytest.fail(
            "Use a disposable CouchDB and set ALDER_TEST_COUCHDB_DISPOSABLE=1"
        )
    url = os.environ.get("ALDER_TEST_COUCHDB_URL")
    username = os.environ.get("ALDER_TEST_COUCHDB_USER")
    password = os.environ.get("ALDER_TEST_COUCHDB_PASSWORD")
    if not url or not username or not password:
        pytest.fail("Configure ALDER_TEST_COUCHDB_URL, USER and PASSWORD")
    parsed = httpx2.URL(url)
    if (
        parsed.host not in ("localhost", "127.0.0.1", "::1")
        or parsed.username
        or parsed.password
        or parsed.query
        or parsed.fragment
    ):
        pytest.fail(
            "Integration tests require a loopback URL without credentials"
        )
    with httpx2.Client(
        base_url=url.rstrip("/") + "/",
        auth=(username, password),
        trust_env=False,
        timeout=5,
    ) as admin:
        deadline = monotonic() + 45
        while monotonic() < deadline:
            try:
                response = admin.get("_up")
                if response.status_code == httpx2.codes.OK:
                    break
            except httpx2.TransportError:
                pass
            sleep(0.5)
        else:
            pytest.fail("Disposable CouchDB did not become ready")

        for database in ("_users", "_replicator", "_global_changes"):
            response = admin.put(database, params={"n": 1, "q": 1})
            if response.status_code != httpx2.codes.PRECONDITION_FAILED:
                response.raise_for_status()

        yield admin


@pytest.fixture
def couchdb_member(couchdb_admin: httpx2.Client) -> Iterator[CouchDBConfig]:
    """Create an isolated database and a non-admin member account."""
    database = f"alder-test-{uuid4().hex}"
    username = f"alder-member-{uuid4().hex}"
    password = token_urlsafe(24)
    user_id = quote(f"org.couchdb.user:{username}", safe="")
    user_path = f"_users/{user_id}"
    user_created = False
    database_created = False
    try:
        response = couchdb_admin.put(
            user_path,
            json={
                "name": username,
                "password": password,
                "roles": [],
                "type": "user",
            },
        )
        response.raise_for_status()
        user_created = True
        couchdb_admin.put(database, params={"n": 1, "q": 1}).raise_for_status()
        database_created = True
        couchdb_admin.put(
            f"{database}/_security",
            json={
                "admins": {"names": [], "roles": []},
                "members": {"names": [username], "roles": []},
            },
        ).raise_for_status()
        yield CouchDBConfig.model_validate(
            {
                "url": str(couchdb_admin.base_url),
                "database": database,
                "username": username,
                "password": password,
            }
        )
    finally:
        try:
            if database_created:
                response = couchdb_admin.delete(database)
                if response.status_code != httpx2.codes.NOT_FOUND:
                    response.raise_for_status()
        finally:
            if user_created:
                user = couchdb_admin.get(user_path)
                user.raise_for_status()
                couchdb_admin.delete(
                    user_path, params={"rev": user.json()["_rev"]}
                ).raise_for_status()
