"""JobPilot AI FastAPI application."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import assist, digest, health, internal, jobs, matching
from app.core.logging import configure_logging, get_logger
from app.core.settings import get_settings

configure_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings = get_settings()
    logger.info(
        "Starting %s (%s) tz=%s db_configured=%s",
        settings.app_name,
        settings.app_env,
        settings.app_timezone,
        settings.db_configured,
    )
    yield
    logger.info("Shutting down API")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version="0.2.0",
        lifespan=lifespan,
        description=(
            "Job discovery API. Never auto-submits applications. "
            "Never invents posting dates."
        ),
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(health.router)
    app.include_router(jobs.router)
    app.include_router(matching.router)
    app.include_router(assist.router)
    app.include_router(internal.router)
    app.include_router(digest.router)
    return app


app = create_app()
