"""Application package helpers — suggestions only, never auto-submit."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.core.security import require_user
from app.services.llm import (
    generate_cover_letter,
    generate_resume_suggestions,
    get_llm_provider,
)
from app.services.match_store import persist_match
from app.services.matching import score_job_against_profile

router = APIRouter(prefix="/assist", tags=["assist"])


class AssistRequest(BaseModel):
    job_id: str | None = None
    job_title: str
    company_name: str = "Company"
    job_description: str | None = None
    location_raw: str | None = None
    work_arrangement: str | None = None
    freshness_class: str = "date_unverified"
    profile_bullets: list[str] = Field(default_factory=list)
    resume_text: str | None = None
    resume_id: str | None = None
    preferred_locations: list[str] | None = None
    target_roles: list[str] | None = None
    persist: bool = False


class CoverLetterResponse(BaseModel):
    cover_letter: str
    provider: str
    note: str = "Suggestion only. JobPilot never submits applications."


class ResumeSuggestResponse(BaseModel):
    suggestions: str
    provider: str
    note: str = "Suggestion only. Do not invent experience beyond the resume."


class ScoreAndStoreResponse(BaseModel):
    match_score: float
    recommendation: str
    explanation: str
    persisted: bool
    match_id: str | None = None


@router.post("/cover-letter", response_model=CoverLetterResponse)
async def cover_letter(
    body: AssistRequest,
    claims: dict[str, Any] = Depends(require_user),
) -> CoverLetterResponse:
    _ = claims
    text = await generate_cover_letter(
        job_title=body.job_title,
        company_name=body.company_name,
        job_description=body.job_description,
        resume_text=body.resume_text,
        profile_bullets=body.profile_bullets,
    )
    return CoverLetterResponse(cover_letter=text, provider=get_llm_provider().name)


@router.post("/resume-suggestions", response_model=ResumeSuggestResponse)
async def resume_suggestions(
    body: AssistRequest,
    claims: dict[str, Any] = Depends(require_user),
) -> ResumeSuggestResponse:
    _ = claims
    text = await generate_resume_suggestions(
        job_title=body.job_title,
        job_description=body.job_description,
        resume_text=body.resume_text,
    )
    return ResumeSuggestResponse(suggestions=text, provider=get_llm_provider().name)


@router.post("/score-and-store", response_model=ScoreAndStoreResponse)
async def score_and_store(
    body: AssistRequest,
    claims: dict[str, Any] = Depends(require_user),
) -> ScoreAndStoreResponse:
    user_id = str(claims.get("sub"))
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
    )
    stored = None
    if body.persist and body.job_id:
        stored = persist_match(
            user_id=user_id,
            job_id=body.job_id,
            result=result,
            resume_id=body.resume_id,
            model_provider="heuristic+" + get_llm_provider().name,
        )
    return ScoreAndStoreResponse(
        match_score=result.match_score,
        recommendation=result.recommendation,
        explanation=result.explanation,
        persisted=bool(stored),
        match_id=(stored or {}).get("id"),
    )
