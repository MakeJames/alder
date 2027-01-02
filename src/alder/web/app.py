"""Contains the FastAPI application instance and configuration."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from alder.persistence import open_persistence
from alder.settings import AppSettings
from alder.web.routers import router


def create_app(*, settings: AppSettings | None = None) -> FastAPI:
    """Create the FastAPI application and configure its startup lifespan.

    The lifespan initialises persistence once for each runtime.
    By default, it disables the automatic documentation endpoints,
    and mounts the static files and JavaScript directories.

    Server settings can be provided via the `settings` parameter.
    By default the application will load the configuration
    from the environment.
    See the .env.example file for the available configuration options.

    Args:
        settings (AppSettings | None): Optional server settings.
            If not provided, the application will load the configuration
            from the environment.

    Returns:
        FastAPI: The configured FastAPI application instance.

    """
    if settings is None:
        settings = AppSettings()

    config = settings.db_config

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        with open_persistence(config) as persistence:
            application.state.db = persistence
            try:
                yield
            finally:
                del application.state.db

    app = FastAPI(
        lifespan=lifespan,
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
