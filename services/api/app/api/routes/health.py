"""Health check route."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.core.settings import Settings, get_settings
from app.models.schemas import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health(settings: Settings = Depends(get_settings)) -> HealthResponse:
    return HealthResponse(
        status="ok",
        app=settings.app_name,
        env=settings.app_env,
        timezone=settings.app_timezone,
        db_configured=settings.db_configured,
    )
