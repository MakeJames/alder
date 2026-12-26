"""Application settings."""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    """Settings for application metadata."""

    title: str = Field(default="Alder", min_length=1)
    version: str = Field(default="0.1.0", min_length=1)

    model_config = SettingsConfigDict(
        env_prefix="ALDER_",
        frozen=True,
    )
