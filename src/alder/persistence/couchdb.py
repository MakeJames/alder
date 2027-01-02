"""CouchDB connection, readiness and direct document operations."""

import re
from collections.abc import Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import replace
from ipaddress import ip_address
from time import perf_counter
from typing import Literal, Never, Self
from urllib.parse import quote

import httpx2
import structlog
from pydantic import (
    AnyHttpUrl,
    BaseModel,
    ConfigDict,
    Field,
    SecretStr,
    ValidationError,
    model_validator,
)

from alder.persistence.client import DocumentClient
from alder.persistence.document import (
    DOCUMENT_ADAPTER,
    Document,
    JsonObject,
    JsonValue,
)
from alder.persistence.errors import (
    DocumentConflictError,
    DocumentNotFoundError,
    DocumentTransportError,
)
from alder.persistence.query import TimestampRange

log = structlog.get_logger(__name__)


class CouchDBConfig(BaseModel):
    """Connection settings for a provisioned database.

    Attributes:
        url: CouchDB server URL or reverse-proxy base URL.
        database: The provisioned database name.
        username: The application's database member account.
        password: The account's password.
        timeout: HTTP timeout in seconds for each network operation.
        max_connections: Maximum connections in the process-local pool.

    """

    model_config = ConfigDict(frozen=True, hide_input_in_errors=True)

    url: AnyHttpUrl = Field(repr=False)
    database: str = Field(pattern=r"^[a-z][a-z0-9_$()+/-]*$")
    username: str = Field(min_length=1, pattern=r"^[^:]+$", repr=False)
    password: SecretStr = Field(min_length=1, repr=False)
    timeout: float = Field(default=5.0, gt=0, le=60, allow_inf_nan=False)
    max_connections: int = Field(default=10, ge=1, le=100)

    @model_validator(mode="after")
    def validate_url(self) -> Self:
        """Validate the connection URL and require TLS off loopback."""
        if self.url.username is not None or self.url.password is not None:
            raise ValueError(
                "Supply CouchDB credentials separately from the URL"
            )
        if self.url.query is not None or self.url.fragment is not None:
            raise ValueError("CouchDB URL must omit the query and fragment")
        if self.url.scheme == "http" and not _loopback(self.url.host or ""):
            raise ValueError("CouchDB requires HTTPS outside loopback")
        return self


def _loopback(host: str) -> bool:
    if host == "localhost":
        return True
    try:
        return ip_address(host.strip("[]")).is_loopback
    except ValueError:
        return False


class _Identity(BaseModel):
    name: str
    roles: list[str]


class _Session(BaseModel):
    ok: Literal[True]
    user_ctx: _Identity = Field(alias="userCtx")


class _Database(BaseModel):
    db_name: str


class _Principals(BaseModel):
    names: list[str] = Field(default_factory=list)
    roles: list[str] = Field(default_factory=list)

    def includes(self, identity: _Identity) -> bool:
        return identity.name in self.names or bool(
            set(identity.roles) & set(self.roles)
        )


class _Security(BaseModel):
    admins: _Principals
    members: _Principals


class _CouchDocument(BaseModel):
    model_config = ConfigDict(extra="forbid")
    document_id: str = Field(alias="_id", min_length=1)
    revision: str = Field(alias="_rev", min_length=1)
    data: JsonObject

    def document(self) -> Document:
        return Document(self.document_id, self.data, self.revision)


class _RowValue(BaseModel):
    rev: str
    deleted: bool = False


class _BulkRow(BaseModel):
    key: str
    id: str | None = None
    error: str | None = None
    value: _RowValue | None = None
    doc: dict[str, object] | None = None


class _BulkResponse(BaseModel):
    rows: list[_BulkRow]


class _WriteResponse(BaseModel):
    ok: Literal[True]
    id: str
    rev: str = Field(min_length=1)


def _validate_document_id(document_id: str) -> None:
    # CouchDB reserves underscore-prefixed IDs for administrative endpoints.
    # Dot segments must not escape the configured database URL.
    if (
        not isinstance(document_id, str)
        or not document_id
        or document_id.startswith("_")
        or document_id in (".", "..")
    ):
        raise ValueError("Unsupported CouchDB document identifier")


def _elapsed_ms(started: float) -> float:
    return round((perf_counter() - started) * 1000, 3)


class CouchDBDocumentClient(DocumentClient):
    """CouchDB document client backed by an authenticated HTTP pool.

    The provisioned database and its access controls belong to deployment.
    The runtime checks access using its own database member credentials.

    """

    def __init__(self, config: CouchDBConfig, http: httpx2.Client) -> None:
        """Initialise the connection with a configured HTTP client.

        Args:
            config: The database configuration.
            http: The authenticated, pooled HTTP client.

        """
        self._config = config
        self._http = http
        self._database_path = quote(config.database, safe="")

    def _get[ModelT: BaseModel](
        self, path: str, model: type[ModelT], operation: str
    ) -> ModelT:
        started = perf_counter()
        try:
            response = self._http.get(path)
        except httpx2.HTTPError:
            log.error(
                "CouchDB readiness request failed",
                operation=operation,
                duration_ms=round((perf_counter() - started) * 1000, 3),
            )
            raise DocumentTransportError(
                "CouchDB readiness request failed"
            ) from None
        duration = round((perf_counter() - started) * 1000, 3)
        if response.status_code != httpx2.codes.OK:
            log.error(
                "CouchDB readiness request rejected",
                operation=operation,
                status_code=response.status_code,
                duration_ms=duration,
            )
            raise DocumentTransportError(
                "CouchDB readiness request rejected "
                f"(HTTP {response.status_code})"
            )
        try:
            result = model.model_validate_json(response.content, strict=True)
        except ValidationError:
            log.error(
                "CouchDB readiness response invalid",
                operation=operation,
                duration_ms=duration,
            )
            raise DocumentTransportError(
                "CouchDB readiness response invalid"
            ) from None
        log.debug(
            "CouchDB readiness request",
            operation=operation,
            duration_ms=duration,
        )
        return result

    def verify_ready(self) -> None:
        """Confirm authentication, database availability and member-only access.

        Raises:
            DocumentTransportError: If CouchDB is unavailable,
                the responses are invalid,
                or the credentials lack explicit member-only access.

        """
        session = self._get("_session", _Session, "session")
        identity = session.user_ctx
        if identity.name != self._config.username or "_admin" in identity.roles:
            log.error("CouchDB runtime identity rejected")
            raise DocumentTransportError(
                "CouchDB requires a non-admin application identity"
            )

        self._verify_database()

        security = self._get(
            f"{self._database_path}/_security", _Security, "security"
        )
        if security.admins.includes(identity) or not security.members.includes(
            identity
        ):
            log.error("CouchDB runtime database permissions rejected")
            raise DocumentTransportError(
                "CouchDB requires explicit database member-only access"
            )

    def _verify_database(self) -> None:
        database = self._get(self._database_path, _Database, "database")
        if database.db_name != self._config.database:
            log.error("CouchDB returned an unexpected database")
            raise DocumentTransportError(
                "CouchDB returned an unexpected database"
            )

    def _document_path(self, document_id: str) -> str:
        _validate_document_id(document_id)
        return f"{self._database_path}/{quote(document_id, safe='')}"

    def _request(
        self,
        method: str,
        path: str,
        operation: str,
        *,
        data: JsonObject | None = None,
    ) -> tuple[httpx2.Response, float]:
        started = perf_counter()
        try:
            response = self._http.request(method, path, json=data)
        except httpx2.HTTPError:
            log.error(
                "CouchDB document request failed",
                operation=operation,
                duration_ms=_elapsed_ms(started),
            )
            raise DocumentTransportError(
                "CouchDB document request failed"
            ) from None
        return response, _elapsed_ms(started)

    @staticmethod
    def _reject(operation: str, status: int, duration_ms: float) -> Never:
        log.error(
            "CouchDB document request rejected",
            operation=operation,
            status_code=status,
            duration_ms=duration_ms,
        )
        raise DocumentTransportError(
            f"CouchDB document request rejected (HTTP {status})"
        )

    @staticmethod
    def _invalid(operation: str, duration_ms: float) -> Never:
        log.error(
            "CouchDB document response invalid",
            operation=operation,
            duration_ms=duration_ms,
        )
        raise DocumentTransportError(
            "CouchDB document response invalid"
        ) from None

    def _parse[ModelT: BaseModel](
        self,
        response: httpx2.Response,
        model: type[ModelT],
        operation: str,
        duration_ms: float,
    ) -> ModelT:
        try:
            return model.model_validate_json(response.content, strict=True)
        except ValidationError:
            self._invalid(operation, duration_ms)

    def _exists(self, path: str, operation: str) -> tuple[bool, float]:
        response, duration = self._request("HEAD", path, operation)
        if response.status_code == httpx2.codes.NOT_FOUND:
            self._verify_database()
            return False, duration
        if response.status_code != httpx2.codes.OK:
            self._reject(operation, response.status_code, duration)
        return True, duration

    def check(self, document_id: str) -> bool:
        """Check whether a document exists without fetching its payload.

        Args:
            document_id: The document identifier.

        Returns:
            True if the document exists, False if absent.

        Raises:
            ValueError: If the identifier names a reserved endpoint.
            DocumentTransportError: If the database or provider is unavailable.

        """
        found, duration = self._exists(
            self._document_path(document_id), "check"
        )
        log.debug(
            "Document operation",
            operation="check",
            outcome="found" if found else "not_found",
            duration_ms=duration,
        )
        return found

    def get(self, document_id: str) -> Document:
        """Retrieve a document with its current revision.

        Args:
            document_id: The document identifier.

        Returns:
            An independent copy of the stored document.

        Raises:
            ValueError: If the identifier names a reserved endpoint.
            DocumentNotFoundError: If the document is absent.
            DocumentTransportError: If retrieval fails or the response is
                invalid.

        """
        response, duration = self._request(
            "GET", self._document_path(document_id), "get"
        )
        if response.status_code == httpx2.codes.NOT_FOUND:
            self._verify_database()
            log.debug(
                "Document operation",
                operation="get",
                outcome="not_found",
                duration_ms=duration,
            )
            raise DocumentNotFoundError(document_id)
        if response.status_code != httpx2.codes.OK:
            self._reject("get", response.status_code, duration)
        result = self._parse(response, _CouchDocument, "get", duration)
        if result.document_id != document_id:
            self._invalid("get", duration)
        log.debug(
            "Document operation",
            operation="get",
            outcome="found",
            duration_ms=duration,
        )
        return result.document()

    def _bulk_document(
        self, row: _BulkRow, identifier: str, duration: float
    ) -> Document:
        if row.key != identifier:
            self._invalid("fetch", duration)
        if row.error == "not_found" or (
            row.value is not None and row.value.deleted
        ):
            log.debug(
                "Document operation",
                operation="fetch",
                outcome="not_found",
                duration_ms=duration,
            )
            raise DocumentNotFoundError(identifier)
        if (
            row.error is not None
            or row.id != identifier
            or row.doc is None
            or row.value is None
        ):
            self._invalid("fetch", duration)
        try:
            result = _CouchDocument.model_validate(row.doc, strict=True)
        except ValidationError:
            self._invalid("fetch", duration)
        if result.document_id != identifier or result.revision != row.value.rev:
            self._invalid("fetch", duration)
        return result.document()

    def fetch(self, document_ids: Sequence[str]) -> list[Document]:
        """Retrieve independent documents in input order, including repetitions.

        Args:
            document_ids: The requested identifiers.

        Returns:
            Documents and their revisions.
            An empty request returns an empty list.

        Raises:
            ValueError: If an identifier names a reserved endpoint.
            DocumentNotFoundError: For the first absent identifier in input
                order.
            DocumentTransportError: If retrieval fails or the response is
                invalid.

        """
        identifiers = list(document_ids)
        if not identifiers:
            return []
        for identifier in identifiers:
            _validate_document_id(identifier)
        keys: list[JsonValue] = list(identifiers)
        response, duration = self._request(
            "POST",
            f"{self._database_path}/_all_docs",
            "fetch",
            data={"keys": keys, "include_docs": True},
        )
        if response.status_code != httpx2.codes.OK:
            self._reject("fetch", response.status_code, duration)
        result = self._parse(response, _BulkResponse, "fetch", duration)
        if len(result.rows) != len(identifiers):
            self._invalid("fetch", duration)
        documents = [
            self._bulk_document(row, identifier, duration)
            for row, identifier in zip(result.rows, identifiers, strict=True)
        ]
        log.debug(
            "Document operation",
            operation="fetch",
            outcome="success",
            result_count=len(documents),
            duration_ms=duration,
        )
        return documents

    def query(
        self,
        match: Mapping[str, str],
        *,
        interval: TimestampRange | None = None,
    ) -> list[Document]:
        """Find documents by field predicates.

        Raises:
            NotImplementedError: Until Mango query support is implemented.

        """
        raise NotImplementedError("CouchDB queries are not implemented")

    def put(self, document: Document) -> Document:
        """Create a document or replace it using its current revision.

        Replacement verifies existence before the conditional write.
        CouchDB retains the revision precondition across concurrent updates
        and ordinary deletion, which leaves a tombstone.

        Args:
            document: The payload and optional revision to persist.

        Returns:
            An independent document with the confirmed new revision.

        Raises:
            ValueError: If the document or identifier is invalid.
            DocumentConflictError: If a write precondition fails.
            DocumentTransportError: If the provider fails to confirm the write.
                The write outcome may be unknown.

        """
        started = perf_counter()
        validated = DOCUMENT_ADAPTER.validate_python(
            {
                "document_id": document.document_id,
                "data": document.data,
                "revision": document.revision,
            },
            extra="forbid",
        )
        path = self._document_path(validated.document_id)
        action = "create" if validated.revision is None else "replace"
        data: JsonObject = {
            "_id": validated.document_id,
            "data": validated.data,
        }
        if validated.revision is not None:
            # CouchDB revisions require a positive generation and signature.
            if re.fullmatch(r"[1-9][0-9]*-.+", validated.revision) is None:
                log.debug(
                    "Document operation",
                    operation="put",
                    outcome="conflict",
                    action=action,
                    duration_ms=0,
                )
                raise DocumentConflictError(validated.document_id)
            # CouchDB accepts a supplied revision when creating an absent
            # document. Verify existence before attempting a replacement.
            # The supplied revision remains the atomic write precondition.
            found, _ = self._exists(path, "put")
            if not found:
                log.debug(
                    "Document operation",
                    operation="put",
                    outcome="conflict",
                    action=action,
                    duration_ms=_elapsed_ms(started),
                )
                raise DocumentConflictError(validated.document_id)
            data["_rev"] = validated.revision

        response, _ = self._request("PUT", path, "put", data=data)
        duration = _elapsed_ms(started)
        if response.status_code == httpx2.codes.CONFLICT:
            log.debug(
                "Document operation",
                operation="put",
                outcome="conflict",
                action=action,
                duration_ms=duration,
            )
            raise DocumentConflictError(validated.document_id)
        if (
            response.status_code == httpx2.codes.NOT_FOUND
            and validated.revision is not None
        ):
            self._verify_database()
            log.debug(
                "Document operation",
                operation="put",
                outcome="conflict",
                action=action,
                duration_ms=duration,
            )
            raise DocumentConflictError(validated.document_id)
        # A 202 response does not confirm a committed write.
        if response.status_code != httpx2.codes.CREATED:
            self._reject("put", response.status_code, duration)
        result = self._parse(response, _WriteResponse, "put", duration)
        if (
            result.id != validated.document_id
            or result.rev == validated.revision
        ):
            self._invalid("put", duration)
        log.info(
            "Document operation",
            operation="put",
            outcome="success",
            action=action,
            duration_ms=duration,
        )
        return replace(validated, revision=result.rev)


@contextmanager
def open_couchdb(
    config: CouchDBConfig, *, transport: httpx2.BaseTransport | None = None
) -> Iterator[CouchDBDocumentClient]:
    """Open and verify a bounded HTTP connection pool.

    Args:
        config: The provisioned database connection settings.
        transport: An optional HTTP transport for testing.

    Yields:
        A verified document client for the lifetime of the context.

    Raises:
        DocumentTransportError: If database readiness checks fail.

    """
    with httpx2.Client(
        base_url=str(config.url).rstrip("/") + "/",
        auth=(config.username, config.password.get_secret_value()),
        headers={"Accept": "application/json"},
        timeout=httpx2.Timeout(config.timeout),
        limits=httpx2.Limits(
            max_connections=config.max_connections,
            max_keepalive_connections=config.max_connections,
        ),
        follow_redirects=False,
        trust_env=False,
        transport=transport,
    ) as http:
        client = CouchDBDocumentClient(config, http)
        client.verify_ready()
        log.info("CouchDB connection initialised")
        yield client
