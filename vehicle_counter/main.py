"""Application factory and ASGI entry point."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from . import __version__
from .api.routes import router
from .config import DEFAULT_MODEL, ensure_directories
from .domain.detection import get_model


@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_directories()
    try:
        get_model(DEFAULT_MODEL)
    except Exception:  # noqa: BLE001 - non-fatal, retried on first job
        pass
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="Vehicle Counter",
        version=__version__,
        lifespan=lifespan,
    )
    app.include_router(router)
    return app


app = create_app()
