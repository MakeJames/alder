"""Contains the FastAPI application instance and configuration."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict

from alder.web.routers import router


class AppSettings(BaseModel):
    """Application settings for the FastAPI application.

    Attributes:
        title (str): The title of the application.
        version (str): The version of the application.

    """

    title: str
    version: str

    model_config = ConfigDict(frozen=True)


def create_app(*, title: str = "Alder", version: str = "0.1.0") -> FastAPI:
    """Create and configures the FastAPI application instance.

    Args:
        title (str): The title of the application.
        version (str): The version of the application.

    Returns:
        FastAPI: The configured FastAPI application instance.

    """
    settings = AppSettings(title=title, version=version)

    app = FastAPI(
        title=settings.title,
        version=settings.version,
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )

    app.include_router(router)

    app.mount(
        "/static",
        StaticFiles(
            directory=Path.joinpath(Path(__file__).parent, "static"),
            html=False,
        ),
        name="static",
    )

    app.mount(
        "/js",
        StaticFiles(
            directory=Path.joinpath(Path(__file__).parent, "js"),
            html=False,
        ),
        name="js",
    )

    return app
