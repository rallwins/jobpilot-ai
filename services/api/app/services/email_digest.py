"""Resend email digest helpers with notification dedupe."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from app.core.logging import get_logger
from app.core.settings import Settings, get_settings

logger = get_logger(__name__)


def build_digest_html(
    *,
    jobs: list[dict[str, Any]],
    dashboard_url: str,
    newly_discovered: int,
    strong_matches: int,
) -> str:
    rows = []
    for job in jobs[:10]:
        rows.append(
            "<tr>"
            f"<td>{job.get('company_name','')}</td>"
            f"<td>{job.get('title','')}</td>"
            f"<td>{job.get('location_raw') or ''}</td>"
            f"<td>{job.get('match_score', '')}</td>"
            f"<td>{job.get('posted_at') or 'Unverified'}</td>"
            f"<td>{job.get('explanation') or ''}</td>"
            f"<td><a href=\"{job.get('canonical_url','')}\">Open</a></td>"
            "</tr>"
        )
    table = (
        "<table border='1' cellpadding='6' cellspacing='0'>"
        "<tr><th>Company</th><th>Title</th><th>Location</th><th>Score</th>"
        "<th>Posted</th><th>Why</th><th>Link</th></tr>"
        + "".join(rows)
        + "</table>"
    )
    return (
        f"<h2>JobPilot AI digest</h2>"
        f"<p>New jobs: {newly_discovered}. Strong matches: {strong_matches}.</p>"
        f"<p>Timezone: Asia/Kolkata. JobPilot never auto-applies.</p>"
        f"{table}"
        f"<p><a href=\"{dashboard_url}\">Open dashboard</a></p>"
    )


def digest_dedupe_key(user_id: str, job_ids: list[str], slot: str) -> str:
    """Stable key so the same jobs are not re-notified for the same digest slot."""
    ordered = ",".join(sorted(job_ids))
    return f"digest:{user_id}:{slot}:{ordered}"


async def send_digest_email(
    *,
    to_email: str,
    subject: str,
    html: str,
    settings: Settings | None = None,
) -> dict[str, Any]:
    cfg = settings or get_settings()
    api_key = getattr(cfg, "resend_api_key", None) or ""
    # settings may not have resend yet — read from env via optional attrs
    from os import getenv

    api_key = api_key or getenv("RESEND_API_KEY", "")
    from_email = getenv("RESEND_FROM_EMAIL", "JobPilot <onboarding@resend.dev>")
    if not api_key:
        logger.warning("RESEND_API_KEY missing; digest skipped")
        return {"status": "skipped", "reason": "resend_not_configured"}

    import httpx

    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            "https://api.resend.com/emails",
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "from": from_email,
                "to": [to_email],
                "subject": subject,
                "html": html,
            },
        )
        if resp.status_code >= 400:
            logger.error("Resend error: %s %s", resp.status_code, resp.text)
            return {"status": "failed", "detail": resp.text}
        data = resp.json()
        return {
            "status": "sent",
            "provider_message_id": data.get("id"),
            "sent_at": datetime.now(timezone.utc).isoformat(),
        }
