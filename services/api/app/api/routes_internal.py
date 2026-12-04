from __future__ import annotations

from fastapi import APIRouter, Depends

from app.core.security import verify_cron_secret
from app.models.schemas import DiscoveryRequest, DiscoveryResponse
from app.services.discovery import run_discovery

router = APIRouter(prefix="/internal", tags=["internal"])


@router.post("/run-discovery", response_model=DiscoveryResponse)
async def run_discovery_endpoint(
    body: DiscoveryRequest | None = None,
    _: None = Depends(verify_cron_secret),
) -> DiscoveryResponse:
    """Scheduled discovery entrypoint. Gated by CRON_SECRET."""
    payload = body or DiscoveryRequest()
    return await run_discovery(
        roles=payload.roles,
        locations=payload.locations,
        freshness_hours=payload.freshness_hours,
        sources=payload.sources,
    )
