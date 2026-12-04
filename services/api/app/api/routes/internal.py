"""Internal/cron routes gated by CRON_SECRET."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from app.core.security import verify_cron_secret
from app.core.settings import Settings, get_settings
from app.models.schemas import DiscoveryRequest, DiscoveryResponse
from app.services.discovery import run_discovery

router = APIRouter(
    prefix="/internal",
    tags=["internal"],
    dependencies=[Depends(verify_cron_secret)],
)


@router.post("/discovery/run", response_model=DiscoveryResponse)
async def trigger_discovery(
    body: DiscoveryRequest | None = None,
    settings: Settings = Depends(get_settings),
) -> DiscoveryResponse:
    payload = body or DiscoveryRequest()
    return await run_discovery(
        roles=payload.roles,
        locations=payload.locations,
        freshness_hours=payload.freshness_hours,
        sources=payload.sources,
        settings=settings,
    )
