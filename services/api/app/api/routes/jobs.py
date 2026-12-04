"""Job list and manual ingestion routes."""

from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.adapters.manual import ManualAdapter
from app.core.security import require_user
from app.core.settings import Settings, get_settings
from app.models.schemas import (
    JobListResponse,
    JobOut,
    ManualIngestRequest,
    ManualIngestResponse,
)
from app.services.freshness import classify_freshness
from app.services.normalize import company_key, location_key, title_key
from app.services.persistence import list_jobs, persist_normalized_job

router = APIRouter(prefix="/jobs", tags=["jobs"])


def _to_job_out(row: dict, *, fallback_source: str | None = None) -> JobOut:
    posted_at = row.get("posted_at")
    if isinstance(posted_at, str):
        try:
            posted_at = datetime.fromisoformat(posted_at.replace("Z", "+00:00"))
        except ValueError:
            posted_at = None
    discovered = row.get("discovered_at")
    if isinstance(discovered, str):
        try:
            discovered = datetime.fromisoformat(discovered.replace("Z", "+00:00"))
        except ValueError:
            discovered = None

    freshness = row.get("freshness_class")
    verified = bool(row.get("posted_at_verified"))
    if not freshness:
        freshness = classify_freshness(posted_at, posted_at_verified=verified)

    return JobOut(
        id=str(row["id"]) if row.get("id") is not None else None,
        canonical_url=row["canonical_url"],
        title=row["title"],
        company_name=row["company_name"],
        company_key=row.get("company_key") or company_key(row["company_name"]),
        title_key=row.get("title_key") or title_key(row["title"]),
        location_raw=row.get("location_raw"),
        location_key=row.get("location_key")
        if "location_key" in row
        else location_key(row.get("location_raw")),
        work_arrangement=row.get("work_arrangement"),
        description=row.get("description"),
        posted_at=posted_at,
        freshness_class=freshness,
        posted_at_verified=verified,
        discovered_at=discovered,
        primary_source_code=row.get("primary_source_code") or fallback_source,
        external_ats_id=row.get("external_ats_id"),
        metadata=row.get("metadata") or {},
    )


@router.get("", response_model=JobListResponse)
async def get_jobs(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    _user: dict = Depends(require_user),
    settings: Settings = Depends(get_settings),
) -> JobListResponse:
    items, total, available = list_jobs(limit=limit, offset=offset, settings=settings)
    if not available:
        return JobListResponse(
            items=[],
            total=0,
            persisted=False,
            message="Database not configured; no persisted jobs available",
        )
    return JobListResponse(
        items=[_to_job_out(row) for row in items],
        total=total,
        persisted=True,
    )


@router.post("/manual", response_model=ManualIngestResponse, status_code=status.HTTP_201_CREATED)
async def ingest_manual(
    body: ManualIngestRequest,
    _user: dict = Depends(require_user),
    settings: Settings = Depends(get_settings),
) -> ManualIngestResponse:
    # Never invent dates: ignore posted_at unless explicitly verified by client flag.
    posted_at = body.posted_at if body.posted_at_verified else None
    posted_verified = bool(body.posted_at_verified and posted_at is not None)

    adapter = ManualAdapter()
    raw = adapter.from_user_payload(
        {
            "url": str(body.url),
            "title": body.title,
            "company_name": body.company_name,
            "location_raw": body.location_raw,
            "description": body.description,
            "work_arrangement": body.work_arrangement,
            "posted_at": posted_at,
            "posted_at_verified": posted_verified,
            "metadata": body.metadata,
        }
    )
    try:
        job = adapter.normalize_job(raw)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    validation = adapter.validate_job(job)
    if not validation.ok:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"errors": validation.errors, "warnings": validation.warnings},
        )

    stored, persisted = persist_normalized_job(
        job,
        source_code="manual",
        raw_payload=raw.payload,
        settings=settings,
    )
    if stored is None:
        # Should not happen — persist always returns ephemeral row
        stored = {
            "canonical_url": job.canonical_url,
            "title": job.title,
            "company_name": job.company_name,
            "company_key": company_key(job.company_name),
            "title_key": title_key(job.title),
            "location_raw": job.location_raw,
            "location_key": location_key(job.location_raw),
            "work_arrangement": job.work_arrangement,
            "description": job.description,
            "posted_at": job.posted_at,
            "freshness_class": classify_freshness(
                job.posted_at, posted_at_verified=job.posted_at_verified
            ),
            "posted_at_verified": job.posted_at_verified,
            "primary_source_code": "manual",
            "external_ats_id": job.external_ats_id,
            "metadata": job.metadata,
        }

    message = (
        "Job ingested and persisted"
        if persisted
        else "Job normalized (database not configured; not persisted)"
    )
    return ManualIngestResponse(
        job=_to_job_out(stored, fallback_source="manual"),
        persisted=persisted,
        message=message,
    )
