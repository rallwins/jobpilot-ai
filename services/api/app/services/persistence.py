"""Supabase persistence helpers for jobs and source listings.

Graceful no-op when service-role DB credentials are not configured.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from app.adapters.base import NormalizedJob
from app.core.logging import get_logger
from app.core.settings import Settings, get_settings
from app.services.dedupe import find_level2_duplicate
from app.services.freshness import classify_freshness
from app.services.normalize import company_key, location_key, title_key

logger = get_logger(__name__)

_client: Any | None = None
_client_checked = False


def reset_client_cache() -> None:
    global _client, _client_checked
    _client = None
    _client_checked = False


def get_supabase_client(settings: Settings | None = None) -> Any | None:
    """Return a service-role Supabase client, or None if not configured."""
    global _client, _client_checked
    cfg = settings or get_settings()
    if not cfg.db_configured:
        if not _client_checked:
            logger.warning(
                "Supabase service role not configured; persistence will be skipped"
            )
            _client_checked = True
        return None
    if _client is not None:
        return _client
    try:
        from supabase import create_client

        _client = create_client(cfg.supabase_url, cfg.supabase_service_role_key)
        _client_checked = True
        return _client
    except Exception as exc:  # pragma: no cover - import/runtime env issues
        logger.exception("Failed to create Supabase client: %s", exc)
        _client_checked = True
        return None


def job_row_from_normalized(
    job: NormalizedJob,
    *,
    source_code: str,
    now: datetime | None = None,
) -> dict[str, Any]:
    current = now or datetime.now(timezone.utc)
    freshness = classify_freshness(
        job.posted_at,
        posted_at_verified=job.posted_at_verified,
        now=current,
    )
    return {
        "canonical_url": job.canonical_url,
        "title": job.title,
        "company_name": job.company_name,
        "company_key": company_key(job.company_name),
        "title_key": title_key(job.title),
        "location_raw": job.location_raw,
        "location_key": location_key(job.location_raw),
        "work_arrangement": job.work_arrangement,
        "description": job.description,
        "posted_at": job.posted_at.isoformat() if job.posted_at else None,
        "freshness_class": freshness,
        "posted_at_verified": job.posted_at_verified,
        "discovered_at": current.isoformat(),
        "primary_source_code": source_code,
        "external_ats_id": job.external_ats_id,
        "metadata": job.metadata or {},
    }


def upsert_job(
    job: NormalizedJob,
    *,
    source_code: str,
    settings: Settings | None = None,
    client: Any | None = None,
) -> dict[str, Any] | None:
    """Upsert a canonical job by canonical_url. Returns the stored row or None."""
    sb = client if client is not None else get_supabase_client(settings)
    if sb is None:
        return None

    row = job_row_from_normalized(job, source_code=source_code)
    # On conflict, refresh mutable fields but keep earliest discovered_at via select+merge
    try:
        existing = (
            sb.table("jobs")
            .select("*")
            .eq("canonical_url", job.canonical_url)
            .limit(1)
            .execute()
        )
        existing_rows = existing.data or []
        prior = existing_rows[0] if existing_rows else None

        # Level 2: link cross-platform duplicates to the canonical job
        if prior is None:
            candidates_resp = (
                sb.table("jobs")
                .select("*")
                .eq("company_key", row["company_key"])
                .eq("title_key", row["title_key"])
                .limit(25)
                .execute()
            )
            level2 = find_level2_duplicate(job, list(candidates_resp.data or []))
            if level2 and level2.canonical_job_id:
                found = (
                    sb.table("jobs")
                    .select("*")
                    .eq("id", level2.canonical_job_id)
                    .limit(1)
                    .execute()
                )
                if found.data:
                    prior = found.data[0]
                    logger.info(
                        "Level-2 dedupe linked %s -> %s (%s)",
                        job.canonical_url,
                        prior["id"],
                        level2.reason,
                    )

        if prior:
            update_payload = {
                "title": row["title"],
                "company_name": row["company_name"],
                "company_key": row["company_key"],
                "title_key": row["title_key"],
                "location_raw": row["location_raw"],
                "location_key": row["location_key"],
                "work_arrangement": row["work_arrangement"],
                "description": row["description"],
                "freshness_class": row["freshness_class"],
                "metadata": row["metadata"],
            }
            # Only set posted_at when newly verified; never invent
            if job.posted_at_verified and job.posted_at is not None:
                update_payload["posted_at"] = row["posted_at"]
                update_payload["posted_at_verified"] = True
            if job.external_ats_id and not prior.get("external_ats_id"):
                update_payload["external_ats_id"] = job.external_ats_id
            result = (
                sb.table("jobs")
                .update(update_payload)
                .eq("id", prior["id"])
                .execute()
            )
            data = result.data or [prior]
            return data[0] if data else prior

        result = sb.table("jobs").insert(row).execute()
        data = result.data or []
        return data[0] if data else row
    except Exception as exc:
        logger.exception("upsert_job failed for %s: %s", job.canonical_url, exc)
        return None


def upsert_job_source_listing(
    *,
    job_id: str,
    source_code: str,
    source_job_url: str,
    external_job_id: str | None,
    raw_payload: dict[str, Any] | None = None,
    settings: Settings | None = None,
    client: Any | None = None,
) -> dict[str, Any] | None:
    sb = client if client is not None else get_supabase_client(settings)
    if sb is None:
        return None

    try:
        source_resp = (
            sb.table("job_sources").select("id").eq("code", source_code).limit(1).execute()
        )
        sources = source_resp.data or []
        if not sources:
            logger.error("Unknown job_sources.code=%s", source_code)
            return None
        source_id = sources[0]["id"]
        now = datetime.now(timezone.utc).isoformat()

        # Prefer match by external_job_id when present
        existing = None
        if external_job_id:
            found = (
                sb.table("job_source_listings")
                .select("*")
                .eq("source_id", source_id)
                .eq("external_job_id", external_job_id)
                .limit(1)
                .execute()
            )
            rows = found.data or []
            if rows:
                existing = rows[0]
        if existing is None:
            found = (
                sb.table("job_source_listings")
                .select("*")
                .eq("source_id", source_id)
                .eq("source_job_url", source_job_url)
                .limit(1)
                .execute()
            )
            rows = found.data or []
            if rows:
                existing = rows[0]

        if existing:
            result = (
                sb.table("job_source_listings")
                .update(
                    {
                        "job_id": job_id,
                        "last_seen_at": now,
                        "raw_payload": raw_payload or {},
                        "external_job_id": external_job_id or existing.get("external_job_id"),
                    }
                )
                .eq("id", existing["id"])
                .execute()
            )
            data = result.data or [existing]
            return data[0] if data else existing

        insert_row = {
            "job_id": job_id,
            "source_id": source_id,
            "source_job_url": source_job_url,
            "external_job_id": external_job_id,
            "raw_payload": raw_payload or {},
            "first_seen_at": now,
            "last_seen_at": now,
        }
        result = sb.table("job_source_listings").insert(insert_row).execute()
        data = result.data or []
        return data[0] if data else insert_row
    except Exception as exc:
        logger.exception("upsert_job_source_listing failed: %s", exc)
        return None


def persist_normalized_job(
    job: NormalizedJob,
    *,
    source_code: str,
    raw_payload: dict[str, Any] | None = None,
    settings: Settings | None = None,
    client: Any | None = None,
) -> tuple[dict[str, Any] | None, bool]:
    """Persist job + source listing. Returns (job_row, persisted)."""
    sb = client if client is not None else get_supabase_client(settings)
    if sb is None:
        # Return an ephemeral representation for API responses
        ephemeral = job_row_from_normalized(job, source_code=source_code)
        ephemeral["id"] = None
        return ephemeral, False

    stored = upsert_job(job, source_code=source_code, settings=settings, client=sb)
    if not stored or not stored.get("id"):
        return stored, False

    upsert_job_source_listing(
        job_id=stored["id"],
        source_code=source_code,
        source_job_url=job.apply_url,
        external_job_id=job.external_ats_id,
        raw_payload=raw_payload,
        settings=settings,
        client=sb,
    )
    return stored, True


def list_jobs(
    *,
    limit: int = 50,
    offset: int = 0,
    settings: Settings | None = None,
    client: Any | None = None,
) -> tuple[list[dict[str, Any]], int, bool]:
    """List jobs from DB. Returns (items, total, persisted_available)."""
    sb = client if client is not None else get_supabase_client(settings)
    if sb is None:
        return [], 0, False
    try:
        count_resp = (
            sb.table("jobs").select("id", count="exact").limit(1).execute()
        )
        total = int(count_resp.count or 0)
        result = (
            sb.table("jobs")
            .select("*")
            .order("discovered_at", desc=True)
            .range(offset, offset + max(limit, 1) - 1)
            .execute()
        )
        return list(result.data or []), total, True
    except Exception as exc:
        logger.exception("list_jobs failed: %s", exc)
        return [], 0, False
