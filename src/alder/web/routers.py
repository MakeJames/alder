"""Defines the API routes for the FastAPI application."""

from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from starlette.templating import Jinja2Templates

router = APIRouter()

templates = Jinja2Templates(
    directory=[
        Path.joinpath(Path(__file__).parent, "templates"),
        Path.joinpath(Path(__file__).parent),
    ],
)


@router.get("/")
async def read_root(request: Request) -> HTMLResponse:
    """Render the index page."""
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"request": {}},
    )


@router.get("/health")
async def health_check() -> dict:
    """Health check endpoint."""
    return {"status": "ok"}
