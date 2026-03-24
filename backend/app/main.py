"""
FastAPI application entrypoint.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .api.routes import analyze, health, history, models_status, reports
from .core.config import get_settings
from .utils.logging import configure_logging


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.logs_dir)

    app = FastAPI(title=settings.app_name)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.frontend_origin, "http://localhost:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    api_prefix = settings.api_prefix
    app.include_router(health.router, prefix=api_prefix)
    app.include_router(analyze.router, prefix=api_prefix)
    app.include_router(history.router, prefix=api_prefix)
    app.include_router(reports.router, prefix=api_prefix)
    app.include_router(models_status.router, prefix=api_prefix)

    app.mount("/storage", StaticFiles(directory=settings.storage_root), name="storage")

    return app


app = create_app()
