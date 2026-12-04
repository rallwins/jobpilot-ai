from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.core.security import require_user
from app.services.matching import DEFAULT_WEIGHTS, score_job_against_profile

router = APIRouter(prefix="/matching", tags=["matching"])


class MatchRequest(BaseModel):
    job_title: str
    job_description: str | None = None
    location_raw: str | None = None
    work_arrangement: str | None = None
    freshness_class: str = "date_unverified"
    profile_bullets: list[str] = Field(default_factory=list)
    resume_text: str | None = None
    preferred_locations: list[str] | None = None
    target_roles: list[str] | None = None
    exclude_relocation: bool = True
    weights: dict[str, float] | None = None


class MatchResponse(BaseModel):
    match_score: float
    matched_skills: list[str]
    missing_skills: list[str]
    experience_match: str
    location_match: str
    seniority_match: str
    recommendation: str
    explanation: str
    risk_factors: list[str]
    scoring_breakdown: dict[str, float]
    eligible: bool
    default_weights: dict[str, float]


@router.post("/score", response_model=MatchResponse)
async def score_match(
    body: MatchRequest,
    claims: dict[str, Any] = Depends(require_user),
) -> MatchResponse:
    _ = claims
    result = score_job_against_profile(
        job_title=body.job_title,
        job_description=body.job_description,
        location_raw=body.location_raw,
        work_arrangement=body.work_arrangement,
        freshness_class=body.freshness_class,
        profile_bullets=body.profile_bullets,
        resume_text=body.resume_text,
        preferred_locations=body.preferred_locations,
        target_roles=body.target_roles,
        exclude_relocation=body.exclude_relocation,
        weights=body.weights,
    )
    return MatchResponse(
        match_score=result.match_score,
        matched_skills=result.matched_skills,
        missing_skills=result.missing_skills,
        experience_match=result.experience_match,
        location_match=result.location_match,
        seniority_match=result.seniority_match,
        recommendation=result.recommendation,
        explanation=result.explanation,
        risk_factors=result.risk_factors,
        scoring_breakdown=result.scoring_breakdown,
        eligible=result.eligible,
        default_weights=DEFAULT_WEIGHTS,
    )
