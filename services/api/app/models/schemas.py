"""Pydantic request/response models for the API."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field, HttpUrl


FreshnessClass = Literal["fresh", "recent", "older", "date_unverified"]
WorkArrangement = Literal["remote", "hybrid", "onsite", "unknown"]


class HealthResponse(BaseModel):
    status: str = "ok"
    app: str
    env: str
    timezone: str
    db_configured: bool


class ManualIngestRequest(BaseModel):
    url: HttpUrl
    title: str | None = None
    company_name: str | None = None
    location_raw: str | None = None
    description: str | None = None
    work_arrangement: WorkArrangement | None = None
    posted_at: datetime | None = Field(
        default=None,
        description="Only set when the user provides an explicit verified date; never invented.",
    )
    posted_at_verified: bool = False
    metadata: dict[str, Any] = Field(default_factory=dict)


class JobOut(BaseModel):
    id: str | None = None
    canonical_url: str
    title: str
    company_name: str
    company_key: str
    title_key: str
    location_raw: str | None = None
    location_key: str | None = None
    work_arrangement: str | None = None
    description: str | None = None
    posted_at: datetime | None = None
    freshness_class: FreshnessClass
    posted_at_verified: bool
    discovered_at: datetime | None = None
    primary_source_code: str | None = None
    external_ats_id: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class ManualIngestResponse(BaseModel):
    job: JobOut
    persisted: bool
    message: str


class JobListResponse(BaseModel):
    items: list[JobOut]
    total: int
    persisted: bool
    message: str | None = None


class DiscoveryRequest(BaseModel):
    roles: list[str] = Field(default_factory=list)
    locations: list[str] = Field(default_factory=list)
    freshness_hours: int | None = None
    sources: list[str] | None = Field(
        default=None,
        description="Optional adapter keys to run; default = all registered enabled adapters",
    )


class SourceRunResult(BaseModel):
    source_code: str
    ok: bool
    jobs_fetched: int = 0
    jobs_normalized: int = 0
    jobs_persisted: int = 0
    status: str | None = None
    error: str | None = None


class DiscoveryResponse(BaseModel):
    sources_ok: int
    sources_failed: int
    jobs_fetched: int
    jobs_persisted: int
    results: list[SourceRunResult]
