"""Persist match results into job_matches."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from app.core.logging import get_logger
from app.core.settings import Settings, get_settings
from app.services.matching import MatchResult
from app.services.persistence import get_supabase_client

logger = get_logger(__name__)


def persist_match(
    *,
    user_id: str,
    job_id: str,
    result: MatchResult,
    resume_id: str | None = None,
    model_provider: str = "heuristic",
    settings: Settings | None = None,
) -> dict[str, Any] | None:
    sb = get_supabase_client(settings or get_settings())
    if sb is None:
        return None

    row = {
        "user_id": user_id,
        "job_id": job_id,
        "resume_id": resume_id,
        "match_score": result.match_score,
        "scoring_breakdown": result.scoring_breakdown,
        "matched_skills": result.matched_skills,
        "missing_skills": result.missing_skills,
        "experience_match": result.experience_match,
        "location_match": result.location_match,
        "seniority_match": result.seniority_match,
        "recommendation": result.recommendation,
        "explanation": result.explanation,
        "risk_factors": result.risk_factors,
        "model_provider": model_provider,
        "scored_at": datetime.now(timezone.utc).isoformat(),
    }
    try:
        # Upsert on (user_id, job_id, resume_id) — resume_id may be null
        existing = (
            sb.table("job_matches")
            .select("id")
            .eq("user_id", user_id)
            .eq("job_id", job_id)
            .limit(1)
            .execute()
        )
        rows = existing.data or []
        if rows:
            updated = (
                sb.table("job_matches")
                .update(row)
                .eq("id", rows[0]["id"])
                .execute()
            )
            return (updated.data or rows)[0]
        inserted = sb.table("job_matches").insert(row).execute()
        data = inserted.data or []
        return data[0] if data else row
    except Exception as exc:
        logger.exception("persist_match failed: %s", exc)
        return None
