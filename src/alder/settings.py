"""Application runtime settings."""

from ipaddress import IPv4Address, IPv6Address, ip_address

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from alder.logging import LogFormat, LogLevel


class AppSettings(BaseSettings):
    """Application runtime settings."""

    title: str = Field(default="Alder", min_length=1)
    version: str = Field(default="0.1.0", min_length=1)

    # Web runtime
    host: IPv4Address | IPv6Address = Field(
        default_factory=lambda: ip_address("127.0.0.1")
    )
    port: int = Field(default=3080, ge=1, le=65535)

    # Logging
    log_level: LogLevel = "INFO"
    log_format: LogFormat = "text"

    model_config = SettingsConfigDict(
        env_prefix="ALDER_",
        frozen=True,
    )
