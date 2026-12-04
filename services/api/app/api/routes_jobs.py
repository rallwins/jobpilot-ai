from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException

from app.adapters.manual import ManualAdapter
from app.core.security import require_user
from app.core.settings import get_settings
from app.models.schemas import JobOut, ManualIngestRequest, ManualIngestResponse
from app.services.freshness import classify_freshness
from app.services.normalize import company_key, location_key, title_key
from app.services.persistence import persist_normalized_job

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.post("/ingest", response_model=ManualIngestResponse)
async def ingest_manual_job(
    body: ManualIngestRequest,
    claims: dict[str, Any] = Depends(require_user),
) -> ManualIngestResponse:
    """Ingest a user-provided job URL / JD. Never auto-applies."""
    _ = claims
    settings = get_settings()
    adapter = ManualAdapter()
    payload = {
        "url": str(body.url),
        "title": body.title,
        "company_name": body.company_name,
        "location_raw": body.location_raw,
        "work_arrangement": body.work_arrangement,
        "description": body.description,
        "posted_at": body.posted_at.isoformat() if body.posted_at else None,
        "posted_at_verified": body.posted_at_verified,
        "metadata": body.metadata,
    }
    try:
        raw = adapter.from_user_payload(payload)
        job = adapter.normalize_job(raw)
        validation = adapter.validate_job(job)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    if not validation.ok:
        raise HTTPException(status_code=400, detail={"errors": validation.errors})

    stored, persisted = persist_normalized_job(
        job,
        source_code="manual",
        raw_payload=raw.payload,
        settings=settings,
    )
    freshness = classify_freshness(
        job.posted_at,
        posted_at_verified=job.posted_at_verified,
    )
    job_out = JobOut(
        id=(stored or {}).get("id"),
        canonical_url=job.canonical_url,
        title=job.title,
        company_name=job.company_name,
        company_key=company_key(job.company_name),
        title_key=title_key(job.title),
        location_raw=job.location_raw,
        location_key=location_key(job.location_raw),
        work_arrangement=job.work_arrangement,
        description=job.description,
        posted_at=job.posted_at,
        freshness_class=(stored or {}).get("freshness_class", freshness),
        posted_at_verified=job.posted_at_verified,
        primary_source_code="manual",
        external_ats_id=job.external_ats_id,
        metadata=job.metadata or {},
    )
    return ManualIngestResponse(
        job=job_out,
        persisted=persisted,
        message=(
            "Job ingested. Application submission remains manual."
            if persisted
            else "Job normalized but not persisted (database not configured)."
        ),
    )
