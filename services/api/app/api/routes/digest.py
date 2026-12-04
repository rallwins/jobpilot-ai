from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.core.security import verify_cron_secret
from app.core.settings import get_settings
from app.services.email_digest import build_digest_html, digest_dedupe_key, send_digest_email

router = APIRouter(prefix="/internal", tags=["internal"])


class DigestRequest(BaseModel):
    to_email: str | None = None
    slot: str = Field(description="morning or evening IST slot label")
    newly_discovered: int = 0
    strong_matches: int = 0
    jobs: list[dict] = Field(default_factory=list)
    dashboard_url: str = "http://localhost:3000/dashboard"


class DigestResponse(BaseModel):
    status: str
    dedupe_key: str
    provider_message_id: str | None = None
    detail: str | None = None


@router.post("/send-digest", response_model=DigestResponse)
async def send_digest(
    body: DigestRequest,
    _: None = Depends(verify_cron_secret),
) -> DigestResponse:
    settings = get_settings()
    from os import getenv

    to_email = body.to_email or getenv("DIGEST_TO_EMAIL", "")
    job_ids = [str(j.get("id") or j.get("canonical_url") or i) for i, j in enumerate(body.jobs)]
    key = digest_dedupe_key("system", job_ids, body.slot)
    if not to_email:
        return DigestResponse(status="skipped", dedupe_key=key, detail="no recipient")

    html = build_digest_html(
        jobs=body.jobs,
        dashboard_url=body.dashboard_url,
        newly_discovered=body.newly_discovered,
        strong_matches=body.strong_matches,
    )
    result = await send_digest_email(
        to_email=to_email,
        subject=f"JobPilot digest ({body.slot}) — {body.strong_matches} strong matches",
        html=html,
        settings=settings,
    )
    return DigestResponse(
        status=str(result.get("status")),
        dedupe_key=key,
        provider_message_id=result.get("provider_message_id"),
        detail=result.get("reason") or result.get("detail"),
    )
