"""Application runtime settings."""

from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

LogLevel = Literal["TRACE", "DEBUG", "INFO", "WARN", "ERROR"]
LogFormat = Literal["json", "text"]


class AppSettings(BaseSettings):
    """Application runtime settings."""

    title: str = Field(default="Alder", min_length=1)
    version: str = Field(default="0.1.0", min_length=1)
    log_level: LogLevel = Field(default="INFO", min_length=1)
    log_format: LogFormat = Field(default="text", min_length=1)

    model_config = SettingsConfigDict(
        env_prefix="ALDER_",
        frozen=True,
    )
