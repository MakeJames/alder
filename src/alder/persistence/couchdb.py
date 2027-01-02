"""Authenticated connection and readiness checks for a provisioned CouchDB."""

from collections.abc import Iterator
from contextlib import contextmanager
from ipaddress import ip_address
from time import perf_counter
from typing import Literal, Self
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

from alder.persistence.errors import DocumentTransportError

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


class CouchDBConnection:
    """Readiness checks using a single authenticated HTTP client.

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

        database = self._get(self._database_path, _Database, "database")
        if database.db_name != self._config.database:
            log.error("CouchDB returned an unexpected database")
            raise DocumentTransportError(
                "CouchDB returned an unexpected database"
            )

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


@contextmanager
def open_couchdb(
    config: CouchDBConfig, *, transport: httpx2.BaseTransport | None = None
) -> Iterator[CouchDBConnection]:
    """Open and verify a bounded HTTP connection pool.

    Args:
        config: The provisioned database connection settings.
        transport: An optional HTTP transport for testing.

    Yields:
        A verified connection for the lifetime of the context.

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
        connection = CouchDBConnection(config, http)
        connection.verify_ready()
        log.info("CouchDB connection initialised")
        yield connection
