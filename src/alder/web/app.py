"""Contains the FastAPI application instance and configuration."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from alder.settings import AppSettings
from alder.web.routers import router


def create_app(*, settings: AppSettings | None = None) -> FastAPI:
    """Create and configures the FastAPI application instance.

    This function initialises the FastAPI application.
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
